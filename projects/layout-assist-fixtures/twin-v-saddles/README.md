# Twin V saddles

**UNPRINTED / Experimental / Draft / HOLD.** Two removable 90° V saddles support cylindrical work for cold manual inspection, layout and gentle marking. Three keyed rectangular sockets offer wide or closer spacing without attaching anything to the workpiece. This is not powered-machine workholding, a clamping fixture or a calibrated V block.

## Kit, geometry and parameters

Print one `spacing-base` (**78 × 160 × 12 mm**) and **two** `v-saddle` parts (**58 × 26 × 40 mm** each). All parts print with their flat bottom on Z=0; the saddles are then seated on the base's 6 mm socket floor. The 34 × 26 × 6 mm foot enters a 34.6 × 26.6 mm socket, giving 0.3 mm per-side clearance. Socket walls and base floor are 6 mm. The saddle expands from 34 to 58 mm width over a 12 mm rise, so its shoulders are 45° rather than unsupported shelves.

Each V has a 3.2 mm root flat at local Z22 and 45° sides to a Z40 lip. Its mathematical apex is Z20.4. The root flat prevents an infinitesimal tip, while the stock is sized to remain clear of that flat and contact both sloping faces. The retained diameter witnesses are **16, 24 and 40 mm**. The default workpiece is a 24 mm diameter × 180 mm long generic round envelope. Socket centres are Y−52, Y0 and Y52, with the outer two active. `active_stations` selects two distinct stations; it does not require printing more saddles.

## Measurement checklist and operation

Measure the actual round diameter where each saddle will touch, usable straight length, end projections, any collars or steps, mass and surface condition. A fluted, tapered or noncircular tool needs its own exact envelope and may not belong in these saddles. Confirm the selected supports touch only robust plain surfaces. The actual object must extend beyond both support lengths and stay clear of the unused socket pod.

Print the saddle-foot fit strip and gauge first. Fit the selected clearance without levering against a socket wall; remove only first-layer flare, then verify the bottom bearing remains flat. Put both saddles into the chosen sockets and check they sit fully down. Lower the workpiece into both V faces. Lift the workpiece before changing spacing. The geometry permits vertical withdrawal of the empty saddles; it does not retain them if the assembly is inverted.

The base's broad footprint supports the declared empty and example loaded assemblies. Place it on a clean level surface. The receipt evaluates an explicit **200 g workpiece** and **0.5 N side-force** scenario using the actual bed polygon and a hypothetical uniformly solid print at 1.24 g/cm³. Its 7.37 restoring-to-overturning moment ratio therefore uses full CAD volume; it is not the mass of the 20% infill evaluation slice. Substituting the actual slicer's **128.98 g kit estimate** gives 125.86 N·mm restoring moment, 21.69 N·mm overturning moment and a ratio of **5.80** for the same simplified scenario. Neither calculation is a rated load or a measured stability result: physical friction, real mass distribution, local contact stress, surface texture and dynamic handling are not validated.

## Independent checks and manufacturing limits

`family-validation.json` fits both actual exported V planes, solves their measured centre axis and checks exact two-face tangency on **each** saddle at all three retained diameters. Each contact includes nonpenetration, positive downward stop and a lifted no-contact negative. These are ideal **line contacts**, not positive-area bearing. Socket bottoms have separately measured positive-area contact. Actual socket openings, floor/column/lip material, seating, withdrawal, stock root gap and loaded centre of mass are recorded.

The shoulders and open Vs are intended to avoid support. Inspect actual first layers and V-root/top-lip slices. A smooth-looking render does not establish printed angle or straightness. Print a representative saddle and measure it before relying on repeatability. Surface liners change both the angle and stock centre; adding one requires actual measured thickness and revalidation. No hardness, rigidity, wear, metrology or workholding claim is made.
