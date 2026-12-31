# IE3 Park V3

Accepted vertical desktop stand for Microsoft IntelliMouse Explorer 3.0, based on a supplied Pro IntelliMouse shape reference rather than a scaled proxy. One-piece gravity retention, easy vertical insertion and withdrawal; the original V2 had only 40 mm engagement and was susceptible to tipping out. V3 deepens the pocket by 25.4 mm, increases the footprint and leaves a sensor relief.

- [Printable STL ZIP](IE3_Park_V3.stl.zip) — extract the exact original binary STL; no remeshing.
- [Original generator](build_dock.py) and [original numerical validation](IE3_Park_V3_validation.json).
- 65.4 mm engagement, 12° lean, 1.2 mm nominal clearance plus grid allowance, 3 mm entry flare, 4.2 mm nominal offset, 6 mm base, 28 mm sensor slot.
- Overall approximately 93 × 84 × 82.2 mm. Original mesh has 1,180,552 triangular faces and one watertight component; 2,947,355 sampled insertion-path positions with no intersections. The owner previously printed and uses this version; no quantified impact-test claim.
- Raw STL SHA-256: de9430ddb4c89e6c3f2aecc7778ea39009f500bbc32be400fbfe67d88e29082d.

## Regenerate

Install NumPy, SciPy, scikit-image, trimesh and Matplotlib, then run `python build_dock.py "Microsoft Pro Intellimouse.stl"` in a separate working folder. Provide the reference mesh yourself; it is not redistributed here. The supplied scan-derived reference came from [Mouse Shape Tester Megapack](https://www.printables.com/model/113133-mouse-shape-tester-megapack/files). Its expected SHA-256 is listed in the original validation file. The cutter and parked reference generated locally are not included in this repository. Keep the cavity smooth (no internal fuzzy skin); print flat-base-down and inspect the slicer preview.
