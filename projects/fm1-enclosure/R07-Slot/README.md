# FM-1 R07-Slot — clean channel-only rear

Exact original R07 styling, omitting only six extra grip scallops and four
diagonal corner scoops. Retains all three extended indent channels, variable
back bevel, port, hardware and fit. The issued front STEP/STL is byte-for-byte
unchanged from R07. See [fit and provenance notes](README.txt) and
[STEP qualification](validation.json).

## Build and verify

Python 3, CadQuery 2.7, OCP 7.8, NumPy and Pillow. Run from this directory:

    python ../R06/build_fm1_case_r06.py --out out_r06
    python style_fm1_r07_slot.py --original out_r06 --out out_r07_slot
    python validate_r07_slot.py out_r07_slot
    python preview_r07_slot.py out_r07_slot

Optional `--original-r07 <extracted R07 kit>` preserves the existing front
files byte-for-byte rather than regenerating them. No raw device source,
private archive or generated binary is required in the repository. No physical
fit or strength claim. Original [R07](../R07/) remains unchanged.

Matching 3 mm [backplates](../Backplates/) are available in both solid and
original-window variants.
