M-VAVE FM-1 protective shell | R07 sculpted rear
Derived subtractively from the exact previously delivered FM1-R06 STEP print kit.
The FRONT STEP and STL are byte-identical to R06. The device fit, internal floor
fillet, tongue, keys, port, nominal fasteners and overall dimensions are unchanged.

User-requested R07 exterior:
1. Variable-width back edge bevel: 3.6 mm across the straights, smoothly easing
   over a 14 mm transition to 1.35 mm at each circular corner. Bevel height 3.6 mm.
2. Three original side/lower channels now open all the way to the back face.
   Their underside develops to 5.65 mm maximum depth, decreasing back to the
   original 3.5 mm before the threaded section. The port side remains clear.
3. Six smooth Bezier-edged grip/shape scallops between fastener lands, four on
   the short sides and two on the long lower side; smooth depth loft approaching
   the seam. Front and rear locating interface is not re-cut.
4. Four 6.5 mm radius curved scoops, cylinders oriented tangent to each diagonal
   corner so that the cut is circular in the corner's radial vertical section;
   maximum nominal inward depth 3.7 mm. The long bevel narrows at corners to
   leave a substantial surrounding mounting-hole land. These are true curved
   B-rep surfaces; not facet-based edit approximations.

R06 original fit assumptions still apply:
Nominal device 161.5 x 96.5 x 18.4 mm, 0.45 mm side and 0.25 mm top clearance;
3 mm inner rear floor fillet; minimum device underside lateral taper about
2.55 mm per side. The tested model assumes 3.0 mm lateral taper, which was
not physically measured. Individual pieces are print-oriented; assembly is in
functional coordinates. 11 M4 x 16 countersunk screws in actual blind helical
threads, 8 locating keys and 4 chamfered 6.4 mm corner mounting through holes.
Connector relief based on photo; fit gauge and real-device fit required.
Do not use fuzzy skin on internal fit, threaded, or mating faces.

Source generation: style_fm1_r07.py --original <extracted-FM1-R06-print-kit>
--out <folder> reads the exact R06 rear and front STEP files and R06 report.
It applies only subtractive native OCCT cuts to the outer rear. The original
R06 generator is retained for full provenance; original R06 geometry remains in
the prior print kit and is not overwritten. validate_r07.py <folder> checks
the exported solids, critical fastener mounting samples, geometry and style.
preview_r07.py <folder> creates a render from actual exported STEP surfaces.
No physical fit, print strength or drop-test rating is claimed.

Reduced rear material volume approximately 8.6% compared with R06. The bounding
box remains 192.5 x 126 x 23.55 mm. The rear is a single valid native solid and
the assembly nominal overlap is zero. Refer to validation.json for actual
qualification status and values. Print a corner gauge first.
