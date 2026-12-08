#!/usr/bin/env python3
"""Plot every critical tool-dock bridge-role layer over preceding real paths.

A bridge-role G-code move is not automatically an unsupported free span. These
plots expose the actual preceding infill for explicit manufacturing review.
"""
from __future__ import annotations

import gc
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

from tool_docks import (TARGETS, arguments, digest, load_inputs, parse_layers,
                        provenance)

ROOT = Path(__file__).resolve().parents[2]


def main():
    args = arguments(__doc__)
    slices = load_inputs(args)
    summary = {"status": "ACTUAL_BRIDGE_LAYER_OVERLAYS_EXTRACTED",
               **provenance(args, slices),
               "bridge_review_script_sha256": digest(Path(__file__)),
               "scope": "Current bridge-role and perimeter centerlines over preceding deposited paths. No inferred physical bridging or unsupported-span pass.",
               "layers": [], "images": []}
    # Retain compact line arrays for plotting, not the complete parsed G-code.
    panels = []
    for variant, part in TARGETS:
        item = slices[(variant, part, False)]
        layers = parse_layers(item)
        levels = sorted(layers)
        for index, z in enumerate(levels):
            selected = layers[z]
            bridges = [m for m in selected if "bridge" in m["role"].lower()]
            if not bridges:
                continue
            previous_z = levels[index-1] if index else None
            previous = layers[previous_z] if previous_z is not None else []
            panels.append({
                "part": part, "z": z,
                "previous": [[m["start"][:2], m["end"][:2]] for m in previous],
                "bridges": [[m["start"][:2], m["end"][:2]] for m in bridges],
                "perimeters": [[m["start"][:2], m["end"][:2]] for m in selected if "perimeter" in m["role"].lower()]})
            summary["layers"].append({
                "variant": variant, "part": part, "z_mm": z,
                "preceding_deposition_z_mm": previous_z,
                "preceding_path_length_mm": sum(m["xy_length_mm"] for m in previous),
                "bridge_role_path_length_mm": sum(m["xy_length_mm"] for m in bridges),
                "maximum_single_bridge_role_move_mm": max(m["xy_length_mm"] for m in bridges),
                "bridge_moves": len(bridges),
                "stl_sha256": item["mesh_sha256"],
                "gcode_sha256": item["receipt"]["gcode_sha256"]})
        del layers
        gc.collect()
    for page, start in enumerate(range(0, len(panels), 6)):
        group = panels[start:start+6]
        fig, axes = plt.subplots(2, 3, figsize=(13, 8), squeeze=False)
        for ax, panel in zip(axes.flat, group):
            ax.add_collection(LineCollection(panel["previous"], color="#a7bec6", linewidths=.65))
            ax.add_collection(LineCollection(panel["bridges"], color="#cd7714", linewidths=.7))
            ax.add_collection(LineCollection(panel["perimeters"], color="#125765", linewidths=.4))
            ax.autoscale(); ax.set_aspect("equal"); ax.tick_params(labelsize=7)
            ax.set_title(f'{panel["part"]}\nBridge layer Z={panel["z"]:.2f} mm', fontsize=9)
        for ax in list(axes.flat)[len(group):]:
            ax.axis("off")
        fig.suptitle("Actual bridge-role layers and preceding deposited paths\nAmber current bridge, teal current perimeters, pale blue preceding layer; centerlines", fontsize=12)
        fig.tight_layout(rect=(0, 0, 1, .92))
        filename = "bridge-role-previous-layer-review" + (f"-{page+1}" if page else "") + ".png"
        fig.savefig(args.output / filename, dpi=115); plt.close(fig)
        summary["images"].append(filename)
    (args.output / "bridge-layer-review-data.json").write_text(json.dumps(summary, indent=2)+"\n")
    print(f'REVIEW_BRIDGES {len(panels)} actual layers in {len(summary["images"])} plots', flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
