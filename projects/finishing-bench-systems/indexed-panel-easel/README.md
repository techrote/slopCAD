# Indexed panel easel

A freestanding fixture for light cold manual layout and gentle finishing of a measured panel. The **same foot, left/right receiver cheeks and panel cradle** provide three retained settings:20°, 45° and 70° above horizontal. Each setting is a separate blind pocket with a real lower root stop and rear bearing surface. A full-width toe supports the panel's lower edge. There is no hinge or friction-only angle clamp.

**Print as exported:** foot flat; each receiver cheek flat on its solid back with blind slots facing upward; cradle on its back with its toe upward. Assemble the separately mirrored receiver cheeks with slots inward. Each cheek's two roots enter the matching sockets in the foot. Choose the same marked geometric station on both cheeks, align the cradle edges, and slide along that slot direction until both root ends seat. Place the panel against the cradle and lower it onto the toe. To change angle, first remove the panel, withdraw the cradle along its current slot direction, and reseat it in both matching stations.

**Default geometry:**172×196×18 mm foot,6 mm base floor;10 mm cheeks with 3.6 mm blind backs and 6.4 mm pocket depth;6 mm cradle,148×140 mm back frame, two 50×65 mm windows and a 22 mm high full-width toe. Each root has two 36 mm long×12 mm deep tabs. Socket clearance 0.35 mm per side. Slot clearance 0.35 mm per nominal side; the cradle is posed against the rear face, leaving 0.7 mm on the opposite face. Each side engages 6 mm into its receiver, with 0.4 mm end clearance. The default assembly shown is 45°.

Measure actual panel width, height, thickness and mass, including any fixture attached to it. Default configured panel 140×160×3 mm and 150 g is an explicit envelope, not a manufacturer-specific object. It overhangs the top of the open frame; test rigidity and support before work. The toe depth and panel thickness must remain compatible. This is not a clamping fixture, machine guard, soldering stand or rated workholding device.

**Qualification at all three settings:** actual left/right root clearances and gravity bearing into the foot; each cradle edge separately has both positive root-stop and rear-face contact; downward press produces interference and upward release loses contact; finite along-slot withdrawal; configured panel back/toe contact and structural clearance; empty and assumed-load centre of mass inside the actual foot support hull. The frame's actual window rims and toe cap are measured from exported mesh, as are all three blind slot backwalls and the complete top-mouth lands/inter-slot webs.

The centre-of-mass calculation assumes uniform solid printed density 1.25 g/cm³ and the declared 150 g panel. It is a geometric comparison, not the mass of an infill print or a force rating. It does not qualify resistance to sliding, tipping under hand pressure, impact, creep or layer separation. Physically test every angle with the intended panel on a level non-slippery bench. `easel-seat-coupon` reproduces the actual 45° blind seat and a matching cradle-root strip; fit it with hand pressure in the coupon plane, not by treating it as a miniature load test.

## Files and current exported bounds

Editable dimensions are in `params.json`; shared editable CAD is `../model.py`. Each component has STL, STEP and a derived section SVG. `validation.json` and `family-validation.json` are the independent geometry receipts. Preview and actual slicer evidence are generated separately.

| Export | Quantity | Individual print bounds, X×Y×Z mm |
|---|---:|---|
| `easel-foot` | 1 | 172.00 × 196.00 × 18.00 |
| `left-receiver` | 1 | 180.00 × 62.00 × 10.00 |
| `right-receiver` | 1 | 180.00 × 62.00 × 10.00 |
| `panel-cradle` | 1 | 148.00 × 140.00 × 22.00 |

**Release status: Experimental / Draft / HOLD. Unprinted; physical fit and service assumptions remain unqualified.**

The 172 mm foot width also preserves an actual 2.12 mm minimum projected border around the complete raised rails, including the faceted base corners. The earlier 164 mm foot allowed a 1 mm corner overhang and generated support; the complete projected-rail check now rejects it.
