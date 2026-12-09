# Portable specialist evidence

`reproduce_review_evidence.py` regenerates the specialist's model views, magnified real-path plots, complete first-layer sheets and binding receipts after the standard Collection III generation, slicing and critical-layer review. It writes only to:

`build/industrial-fabrication-003/review/tool-handling-systems/specialist-details/`

The retained script is below `scripts/`, outside the family-root `*.py` CAD-source binding. Changing this evidence generator does not silently change or require regeneration of the solids. Its own hash and the hashes of the parser, renderer, current inputs and fixed local record are included in the generated specialist receipt.

## CI order

Run the standard geometry generation, parameter trials, all base/support-probe slices and `tools/review_fabrication3.py` first. Then run:

```sh
.venv/bin/python projects/tool-handling-systems/scripts/reproduce_review_evidence.py --require-local-identities
```

This command does not require the main catalogue renderer to have run. It reads the final STL triangles directly through the retained shared renderer and records every assembly pose used.

The standard review tool binds only the critical plots, findings and README that it creates; this generator owns `specialist-details/`. The same sequence can be repeated on an existing build tree without an extra cleanup step. An optional `--clean-output` reset removes only generated `specialist-details/`; it leaves all CAD, fixed review identities and standard evidence intact.

## Gate conditions

Retain `specialist-details/` in the delivery artifact and require the generator's exit status to be zero. The final `specialist-evidence-receipt.json` must report `GENERATED_IDENTITIES_MATCH_LOCAL_INSPECTION`, have an empty `identity_mismatches` list and explicitly record `new_visual_review_performed: false`.

The script enforces these conditions:

- All five current export manifests have matching PASS geometry receipts, current bound source hashes, unchanged actual STL/STEP files and current standard-review bindings.
- Exactly 18 base slices and 18 actual automatic-support probes are present, each authenticated against its G-code, source STL and checked-in slicer profile. Support deposition is reparsed and compared with the slicer receipt.
- Current STL identity, BOM quantity, assembly poses, print orientation and source/profile identities match the fixed local inspection record.
- Every ordered deposited-path identity matches the corresponding local slice identity. Unknown, missing or additional cases cannot be silently substituted.
- Every regenerated output is hashed in the current specialist receipt. The five actual model images, five complete first-layer sheets and five magnified interface plots are regenerated from authenticated source data, not copied from an ignored local build directory.

The gate compares deposited paths at a declared precision of 0.000001 for XYZ, extrusion delta and annotated width, retaining the exact move ordering and role strings. It deliberately ignores comments, filenames and timestamps. It also excludes feedrates, non-extruding travel/retractions and machine startup; this is a visual-path identity, not a complete machine-command or process-equivalence certificate. The full raw G-code SHA-256 remains recorded, and the profile is bound independently.

## Local review remains a local review

`reviewed-identities.json` is the fixed record of the actual local STL, pose, profile and deposited-path identities that accompanied the specialist inspection. Its per-slice scopes distinguish complete first-layer inspection, named detail/critical-layer inspection and numeric-only slicer evidence. It does not assert that all layers or all support modes were visually inspected.

CI must not automatically rewrite that file. The generator performs evidence regeneration and identity comparison; it never claims that it has visually inspected future toolpaths. If a current path or geometry differs, it still emits the new evidence and a mismatch receipt, then fails the required gate. Inspect the change, deliberately update the local review record and narrative when justified, and rerun the gate.

`../qualification-review.json` remains a dated local inspection narrative. Its original raw hashes identify the local artifacts, including receipts whose host metadata can differ on CI. The newly generated specialist receipt identifies the current artifacts and states whether their geometric/deposited-path identities match the fixed local record. All models remain unprinted and physically unqualified.
