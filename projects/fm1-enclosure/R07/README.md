# FM-1 R07 — sculpted rear

Exact source from the owner's delivered R07 STEP print kit, preserved without
changes. Refer to [original fit notes](README.txt) and
[as-delivered qualification report](validation.json). This version adds the
3.6 mm rear bevel easing to 1.35 mm at the corners, extends the three 60°
indent channels to the rear face (5.65 mm maximum depth), and adds six grip
scallops and four diagonal corner scoops. The front is unchanged from R06.

## Regenerate and verify

Python 3, CadQuery 2.7, OCP 7.8, NumPy and Pillow. From this directory:

    python ../R06/build_fm1_case_r06.py --out out_r06
    python style_fm1_r07.py --original out_r06 --out out_r07
    python validate_r07.py out_r07
    python preview_r07.py out_r07

The exact supplied R06 donor can also be used directly in place of regenerating
it. All STEP/STL outputs are generated locally; source-only repository record.
The included original validation report describes the issued R07 artifact.
The STEP export header or tessellation may differ between toolchain versions.
No actual print fit, strength or drop-test qualification is claimed.

See also [R07-Slot](../R07-Slot/) and [matching backplates](../Backplates/).
