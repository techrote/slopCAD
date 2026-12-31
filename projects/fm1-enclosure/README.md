# M-VAVE FM-1 enclosure

- [R06 parametric CAD generator and validation](R06/): exact source from the 30 December 2026 printable kit; two keyed STEP halves, direct M4 threads, recessed sides and four corner mounts. Refer to [original fit assumptions](R06/README.txt). Source-only archive; physical fit and drop rating remain unverified. Regenerate STEP/STL with `python build_fm1_case_r06.py --out out_r06` (CadQuery/OCP), then `python validate_r06.py out_r06`.
- [R07 sculpted rear generator and validation](R07/): exact delivered variant with tapered rear bevel, deeper underside channels, six scallops and four corner scoops. No independently measured fit or strength rating. Source-only, original R06 preserved.
