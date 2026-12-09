# Guard-extension island-order investigation

This is **rejected development evidence**, not an additional product or an accepted alternate toolpath. Both compressed G-code fixtures are **analysis only** and must not be sent to a printer. The accepted ordered identities in `scripts/reviewed-identities.json` and the strict identity gate are unchanged.

## Observed difference

Hosted qualification run 3, source `0cb3888caace9a1ba2c8641ebbdb1056302e646e`, passed the CAD, exported geometry, actual slicing and parameter trials. The tool-handling identity gate rejected the support-disabled `indexed-file-guard/guard-extension` slice. Its STL, assembly poses, source and profile identities matched the local review. The other 35 tool-handling slice identities matched.

The exact comparison found 92,568 deposited moves across 508 layers. Every layer has the same multiset of directed deposited segments, extrusion deltas, annotated widths and role strings at the declared identity precision. Four layers change order:

| Deposited Z / mm | Moves on layer | Moved block | Local reviewed order | Rejected hosted order |
|---:|---:|---:|---|---|
| 63.60 | 139 | 15 perimeter moves | Main shell, then rim island | Rim island, then main shell |
| 66.24 | 140 | 15 perimeter moves | Main shell, then rim island | Rim island, then main shell |
| 85.92 | 140 | 15 perimeter moves | Main shell, then rim island | Rim island, then main shell |
| 86.40 | 140 | 15 perimeter moves | Main shell, then rim island | Rim island, then main shell |

The rim-island path bounds are X 217.93–220.87 mm and Y 192.13–207.87 mm in slicer coordinates. These are open key-window sidewall layers. The first layer and every bridge-role deposited segment remain ordered-identical. The window-roof closures are unaffected. The eight-panel comparison shows actual deposited paths and actual non-extruding XY motion; its images were inspected locally by the specialist and supervising parent.

Actual travel differs on the four changed layers and their immediate successors, at Z 63.84, 66.48, 86.16 and 86.64 mm. The generic slicer's time estimate changes from 3 h 12 min 15 s to 3 h 12 min 17 s; the material estimate remains 59.93 g. The comparison does not establish equal machine commands, timing, cooling, stringing or physical print quality.

## Repeated local probes

Three fresh `--threads 1` slices reproduce the original reviewed ordered identity. Three additional local `--threads 2` slices also reproduce it. These finite local observations do not isolate threading as the sole underlying cause or prove that a different host will reproduce the same order. The supervising pipeline evaluates the global one-thread change and a fresh hosted qualification separately. This record does not silently accept the hosted alternate or weaken ordering to an unordered comparison.

`source-record.json` retains the six actual probe commands, raw hashes, ordered identities and results. Those are dated observations, not trials automatically rerun by the comparison script. The two compressed fixtures preserve the exact original local and rejected hosted G-code; their uncompressed hashes and the independently verified hosted artifact ZIP hash are recorded alongside them.

## Reproduce the exact comparison

From the repository root, using the Collection III environment:

```sh
.venv/bin/python projects/tool-handling-systems/scripts/inspect_slicer_order.py
```

The script authenticates and temporarily decompresses both fixtures, reparses their actual paths, verifies the exact four layer permutations, and redraws the figure and raw layer diff. It writes current reproduction evidence to:

`build/industrial-fabrication-003/review/tool-handling-systems/slicer-order-investigation/`

The retained `guard-extension-order-comparison.json`, `guard-extension-four-layers.diff` and `guard-extension-island-order-comparison.png` are the locally reproduced snapshot. Regeneration records `new_visual_review_performed: false` and `new_slicer_probes_performed: false`. It neither changes the fixtures nor updates accepted identities. All parts remain unprinted, and physical qualification remains outstanding.
