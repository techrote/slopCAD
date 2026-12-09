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

The original artifact was downloaded and authenticated against GitHub's
SHA-256 digest. Its actual folio STL confirms both exterior top bands at
**0.5999985 mm** wide, with **35.9999 mm²** per band. The cable failure receipt
and both mesh identities are retained in
[rejected-candidate evidence](evidence/rejected-119a78f.json). This follow-up
measurement does not regenerate or alter the rejected geometry.

No historical model or first-collection identity is changed. Candidate failures
are retained as design evidence; they are not printable-release qualification.
Actual geometry, slicing and physical trials remain separate gates.

## Qualified follow-up candidate

Source `e10f2a32e4953a968f560775cde201b2d768b36a` passed hosted run
[48191220865](https://github.com/techrote/slopCAD/actions/runs/48191220865):
all seven variants, fifteen exported part entries, thirty actual base and
automatic-support probe slices, two safe parameter changes and three intended
rejections. The coupon keeper repeats product geometry, so the fifteen part
entries are not claimed to be fifteen different products or unique shapes.

| Measured feature | Follow-up result | Requirement or context |
| --- | --- | --- |
| Cable inter-window structural web | 7.999999 mm | The unchanged target is 5 mm |
| Cable closed-window exterior wall | 7.315832 mm | Final mesh section sweep |
| Cable top teeth | At least 12.5 mm | Actual final mouth sections |
| Both folio exterior ledges, top and bed | 1.599998 mm | At least 1.3 mm |
| Cable root-floor bearing | 1254.64 mm² | Actual STEP contact at Z=6 mm |
| Each of five folio root-floor contacts | 404.595 mm² | Actual STEP contact at Z=6 mm |
| Axle bearing, both towers combined | 57.989899 mm² | Actual STEP contact at Z=45 mm |
| Each keeper bearing | 13.254834 mm² | Actual STEP contact at Z=55 mm |

Every seat also passed zero-gap, negligible-intersection, downward-stop and
lifted no-contact checks. The deliberately thin folio setting reached the
exported-face gate and was rejected at 0.6000 mm against the 1.3 mm target.

The artifact was authenticated by SHA-256, and all thirty actual G-codes were
independently reparsed. None deposited automatic support. All twenty-six
critical-layer plot pages were visually inspected, including the actual
first layers, receiver floors and mouths, axle flats and pour transitions.
The observed amber bridge roles occur during top-solid transitions over
internal infill; their totals are not claims of unsupported open-air spans.

The [focused folio paths](evidence/folio-exterior-ledge-paths.png) show three
perimeter centre-lines in the 1.6 mm exterior band at deposited Z=0.24 and
6.00 mm, followed by the inward step at Z=6.24 mm. The
[focused cable paths](evidence/comb-buried-diagonal-paths.png) show the
continuous corrected lower diagonal connection at first, interior and last
plate layers. Complete identities, exact values, inspected image hashes,
quantities and limitations are in the
[follow-up qualification record](evidence/qualification-e10f2a3.json).

This remains an unprinted family candidate. Actual material behaviour,
warping, loaded stability, flow and fit require physical tests. The final
integrated collection must pass its own complete delivery gates.
