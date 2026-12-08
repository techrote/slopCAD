#!/usr/bin/env python3
"""Authenticate precision-family slices and plot critical deposited layers.

This prepares reproducible evidence for visual review. It does not certify a
physical print or automatically claim that a person reviewed the plots.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.ticker import MaxNLocator
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from slice_fabrication import PROFILE, parse_gcode

FAMILY = "precision-instrument-nests"
SADDLES = {"ruler-saddle", "beam-saddle", "brass-saddle", "test-saddle"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True,
                                   allow_nan=False) + "\n")


def authenticate(models, slicing):
    """Bind every supplied part to both actual slice modes and the profile."""
    rows = []
    manifests = sorted(models.glob("*/exports.json"))
    require(bool(manifests), f"No family export manifests in {models}")
    profile_hash = digest(PROFILE)
    for path in manifests:
        manifest = read(path)
        require(manifest["family"] == FAMILY, f"Wrong family in {path}")
        variant = manifest["variant"]
        for part in manifest["parts"]:
            stl = path.parent / part["stl"]
            mesh_hash = digest(stl)
            require(mesh_hash == part["stl_sha256"], f"Changed exported STL: {stl}")
            receipts = []
            for supports in (False, True):
                slug = f'{FAMILY}--{variant}--{part["name"]}'
                if supports:
                    slug += "--support-probe"
                receipt_path = slicing / f"{slug}.json"
                receipt = read(receipt_path)
                gcode = slicing / f"{slug}.gcode"
                require(receipt["status"] == "SLICED", f"Slice failed: {slug}")
                require(receipt["family"] == FAMILY and receipt["variant"] == variant
                        and receipt["part"] == part["name"], f"Slice identity mismatch: {slug}")
                require(receipt["supports_enabled"] is supports,
                        f"Wrong support mode: {slug}")
                require(receipt["source_stl_sha256"] == mesh_hash,
                        f"Stale slice STL binding: {slug}")
                require(receipt["gcode_sha256"] == digest(gcode),
                        f"Changed G-code: {gcode}")
                require(receipt["profile_sha256"] == profile_hash,
                        f"Slicer profile changed: {slug}")
                receipts.append({"mode": "automatic-support-probe" if supports else "base",
                    "gcode": str(gcode), "receipt_sha256": digest(receipt_path),
                    "gcode_sha256": receipt["gcode_sha256"],
                    "profile_sha256": receipt["profile_sha256"],
                    "slicer_version": receipt["slicer_version"],
                    "support_path_length_mm": receipt["support_deposited_path_length_mm"],
                    "estimated_filament_g": receipt["slicer_filament_used_g"],
                    "estimated_time": receipt["slicer_estimated_time"]})
            rows.append({"variant": variant, "part": part["name"],
                "stl_sha256": mesh_hash, "manifest_sha256": digest(path),
                "parameters": manifest["parameters"], "cad": part["cad"],
                "slices": receipts})
    return rows, profile_hash


def centre(receipt):
    command = receipt["command"]
    require("--center" in command, "Slice lacks an explicit XY centre")
    value = command[command.index("--center") + 1]
    require(not any(flag in command for flag in ("--scale", "--rotate", "--rotate-x", "--rotate-y")),
            "Review requires the supplied unscaled, unrotated print orientation")
    result = np.array([float(x) for x in value.split(",")])
    require(result.shape == (2,), "Invalid slicer centre")
    return result


def target(row, levels, offset):
    """Derive relevant levels and crop windows from the exported parameters."""
    p, name = row["parameters"], row["part"]
    bounds = np.array(row["cad"]["bounds_mm"])
    window = [bounds[0, 0] - 2, bounds[1, 0] + 2,
              bounds[0, 1] - 2, bounds[1, 1] + 2]
    swap = False
    if name in SADDLES:
        # Prior-geometry manifests retain the retired control; current ones
        # omit it. Authentication prevents mixing these different meshes.
        foot = p["seat_depth"] - p.get("seat_z_clearance", 0)
        ramp = max((p["support_length"] - p["support_foot_x"]) / 2,
                   (p["support_width"] - p["support_foot_y"]) / 2)
        layer_h = levels[1] - levels[0]
        foot_last = max(i for i, z in enumerate(levels)
                        if z - layer_h / 2 <= foot + 1e-7)
        ramp_last = max(i for i, z in enumerate(levels)
                        if z - layer_h / 2 < foot + ramp - 1e-7)
        wanted = [levels[0], levels[foot_last],
                  levels[min(foot_last + 1, len(levels) - 1)],
                  foot + ramp / 2, levels[ramp_last], levels[-1]]
        description = f"Foot-to-ramp transition; nominal foot {foot:g} mm"
    elif name == "caliper-tray":
        f = p["floor"] - p["seat_depth"]
        wanted = [f - .56, f - .32, f, f + .24, p["floor"], p["floor"] + .24]
        x, y = p["selected_seats_x"][0], p["beam_y"]
        window = [x - 10, x + 10, y - 15, y + 15]
        description = "Socket floor and first open locating layers"
    elif name == "seat-coupon":
        f = p["floor"] - p["seat_depth"]
        wanted = [levels[0], f, f + .24, p["floor"], p["floor"] + .24, levels[-2]]
        description = "Four socket floors and upper wall continuity"
    elif name == "parts-cup":
        f = p["cup_floor"]
        wanted = [f - .4, f - .16, f, f + .32, levels[-2], levels[-1]]
        description = "Cup floor-to-wall transition"
    elif name == "marking-deck":
        a = p["axis_height"]
        wanted = [a - 9.76, a - 5.2, a - 2.56, a - .4, a - .16, a + .08]
        x = p["crossbar_positions_x"][-1]
        window[:2] = [x - p["crossbar_length"] / 2 - 3,
                      x + p["crossbar_length"] / 2 + 3]
        description = "Grooved crossbar; five shaft lanes"
        swap = True
    else:
        return None
    picks = [min(range(len(levels)), key=lambda i: abs(levels[i] - z)) for z in wanted]
    window = [window[0] + offset[0], window[1] + offset[0],
              window[2] + offset[1], window[3] + offset[1]]
    return picks, window, description, swap


def plot(row, slicing, output):
    slug = f'{FAMILY}--{row["variant"]}--{row["part"]}'
    receipt = read(slicing / f"{slug}.json")
    stats, moves = parse_gcode(slicing / f"{slug}.gcode")
    require(stats["gcode_sha256"] == receipt["gcode_sha256"], "G-code changed during review")
    for field in ("deposited_z_levels", "extruding_xy_moves", "support_deposited_path_length_mm"):
        require(stats[field] == receipt[field], f"Reparsed path metric differs: {slug}/{field}")
    levels = sorted(set(round(float(m["end"][2]), 4) for m in moves))
    bounds = np.array(row["cad"]["bounds_mm"])
    offset = centre(receipt) - (bounds[0, :2] + bounds[1, :2]) / 2
    spec = target(row, levels, offset)
    require(spec is not None, "No critical-layer target")
    picks, window, description, swap = spec
    fig, axes = plt.subplots(3 if swap else 2, 2 if swap else 3,
                             figsize=(14, 7.5 if swap else 9), squeeze=False)
    layer_rows = []
    indices = [1, 0] if swap else [0, 1]
    for ax, index in zip(axes.flat, picks):
        z = levels[index]
        selected = [m for m in moves if abs(float(m["end"][2]) - z) < 1e-4]
        groups = {}
        for move in selected:
            groups.setdefault(move["role"], []).append(
                [move["start"][indices], move["end"][indices]])
        for role, lines in groups.items():
            lower = role.lower()
            color = ("#ba352b" if "support" in lower else "#d88e1c" if "bridge" in lower
                     else "#006b76" if "external" in lower else "#5b8589")
            ax.add_collection(LineCollection(lines, colors=color, linewidths=.6))
        ax.set_xlim(window[2:] if swap else window[:2])
        ax.set_ylim(window[:2] if swap else window[2:])
        ax.set_aspect("equal")
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.yaxis.set_major_locator(MaxNLocator(6))
        ax.tick_params(labelsize=7)
        ax.set_facecolor("#f7fafb")
        ax.set_title(f"Layer {index + 1}; deposited Z={z:.2f} mm", fontsize=10)
        ax.set_xlabel(f'Slicer {"Y" if swap else "X"} / mm', fontsize=8)
        ax.set_ylabel(f'Slicer {"X" if swap else "Y"} / mm', fontsize=8)
        layer_rows.append({"deposited_z_mm": z, "layer_index_1based": index + 1,
            "whole_layer_path_by_role_mm": {role: sum(m["xy_length_mm"] for m in selected
                if m["role"] == role) for role in groups}})
    fig.suptitle(f'{row["part"]}: {description}\n'
                 "Actual deposited paths; teal exterior, amber bridge, red support", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, .93))
    path = output / f'{row["variant"]}--{row["part"]}--critical-layers.png'
    fig.savefig(path, dpi=140)
    plt.close(fig)
    del moves
    gc.collect()
    return {"variant": row["variant"], "part": row["part"], "scope": description,
        "source_stl_sha256": row["stl_sha256"], "source_gcode_sha256": receipt["gcode_sha256"],
        "profile_sha256": receipt["profile_sha256"], "plot": path.name,
        "plot_sha256": digest(path), "layers": layer_rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=Path, required=True, help="Precision family directory")
    parser.add_argument("--slicing", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-run", help="Provenance label; not a substitute for hash checks")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    result = {"family": FAMILY, "status": "FAILED", "source_run": args.source_run,
        "review_script_sha256": digest(__file__), "gcode_parser_sha256": digest(ROOT / "tools/slice_fabrication.py"),
        "scope": "Authenticated actual G-code and critical layer plots prepared for visual review; physical printing untested"}
    destination = args.output / "precision-review-evidence.json"
    try:
        rows, profile_hash = authenticate(args.models, args.slicing)
        targets = SADDLES | {"caliper-tray", "seat-coupon", "parts-cup", "marking-deck"}
        plots = [plot(row, args.slicing, args.output) for row in rows if row["part"] in targets]
        result.update(status="AUTHENTICATED_PLOTS_READY", profile_sha256=profile_hash,
                      part_count=len(rows), slice_count=2 * len(rows), parts=rows, plots=plots,
                      human_review="REQUIRED; plotting alone is not review or a print qualification")
    except Exception as exc:
        result["error"] = str(exc)
        write(destination, result)
        raise
    write(destination, result)
    print(json.dumps({"status": result["status"], "parts": len(rows),
                      "slices": 2 * len(rows), "critical_plots": len(plots)}), flush=True)


if __name__ == "__main__":
    main()
