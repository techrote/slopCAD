# Bench Service Systems — measured design history

The first hosted candidate was commit
`119a78f0c537a4a76962ee4d6392e298a3c7f514`, run
[48189094053](https://github.com/techrote/slopCAD/actions/runs/48189094053).
Six variants passed the common and independent family gates. The cable comb
failed its declared 5 mm structural web requirement: the exported section at
print Z=0.002 mm had a **1.6077 mm inter-void web**.

That rejection exposed a real connection defect. The original diagonal's end
cap was centred 2 mm above the lower root top, leaving only a shallow overlap
and a narrow triangular neck between the two neighbouring window boundaries.
The correction moves the lower endpoint 4 mm into the root and the upper
endpoint 4 mm into the top rail. The structural target remains 5 mm; its
acceptance depends on a newly generated and measured export.

A separate source review found a folio base rib projecting only **0.6 mm**
beyond its side wall. Its centre was moved outward and the exposed projection
became an explicit parameter, with a **1.6 mm** default. This preserves a
substantial intended-face feature without changing the sheet bay or socket
dimensions. The correction has an independent exported-geometry gate: final
STL horizontal triangles on both ledge tops and the bed face are compared with
the actual main-body silhouette above the step. Both exterior bands must have
at least 1.3 mm measured planar width. A deliberately admitted 0.6 mm setting
must fail that measurement gate, rather than a nominal parameter guard.

The diagonal neck and the exterior ledge are distinct findings. The former is
a load-path defect governed by a 5 mm structural web target; the latter is an
exposed intended-face feature governed by the 1.3 mm face-feature requirement.
Closed-cavity checks alone would not establish the latter.

No historical model or first-collection identity is changed. Candidate failures
are retained as design evidence; they are not printable-release qualification.
Actual geometry, slicing and physical trials remain separate gates.
