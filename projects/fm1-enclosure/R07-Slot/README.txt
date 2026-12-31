M-VAVE FM-1 shell | R07-Slot clean rear variant

Derived from the exact source of the delivered R07, using the original
R06 donor generator. Only the six additional Bezier grip scallops and
four diagonal corner scoops are omitted. The 3.6 mm back bevel (with
1.35 mm corner taper), 14 mm transition and all three long undercut
indent channels reaching the back face (5.65 mm maximum depth) remain.

The front STEP/STL and front corner gauge in this issued kit are copied
byte-for-byte from the owner's delivered R07. Device nominal fit
(161.5 × 96.5 × 18.4 mm), 3 mm inner floor fillet, 8 keys, port notch,
11 blind M4 threads for M4 × 16 countersunk screws, and 4 × 6.4 mm
corner through-holes remain unchanged. Same 192.5 × 126 × 23.55 mm
assembled dimensions. Rear volume 123069.18 mm³, versus original R07
120071.77 mm³ after STEP reimport. Physical fit and drop test not claimed.

Rebuild (Python, CadQuery 2.7/OCP 7.8, NumPy, Pillow):
python build_fm1_case_r06.py --out out_r06
python style_fm1_r07_slot.py --original out_r06 --out out_r07_slot
python validate_r07_slot.py out_r07_slot
python preview_r07_slot.py out_r07_slot

To preserve a previously issued R07 front artifact byte-by-byte rather
than newly exporting from R06, supply --original-r07 <extracted_R07_kit>
to the styling script, as used for this issued kit. Original R06 source
is identical to the committed source in SlopCAD. The retained bevel and
channel boolean cut volumes match the original R07 report exactly. The
separate variant validator tests the full original fit/hardware proof
and confirms positive material where the original extra grips were.

Device taper and connector dimensions were modeled from assumptions;
check physical fit and use the included corner gauge first. Do not
apply fuzzy skin to any critical contact, mating or thread surfaces.
