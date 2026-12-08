#!/usr/bin/env python3
"""Extract critical paths from real tool-dock G-code for manufacturing review.

This authenticates STL/G-code identities and draws actual deposited paths. It
never calls a slicer or treats an annotated bead footprint as a physical print.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import importlib.util
import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon as PatchPolygon
import numpy as np
from shapely.geometry import LineString
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]
FAMILY = "workshop-tool-docks"
TARGETS = (("fit-coupons", "dense-ligament-coupon-face-down"),
           ("splayed-access-rail", "access-rail"),
           ("keyed-bit-cassette", "dock"))
_spec = importlib.util.spec_from_file_location("actual_slicer_paths", ROOT / "tools/slice_fabrication.py")
SLICER = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SLICER)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def arguments(description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--models", type=Path, required=True, help="Family directory containing variant export manifests")
    parser.add_argument("--slicing", type=Path, required=True, help="Actual G-code and slicer receipts")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-run", help="Optional provenance label, for example a hosted workflow run ID")
    return parser.parse_args()


def load_inputs(args):
    """Authenticate all current family slices, including any support probes."""
    exports = {}
    for path in sorted(args.models.glob("*/exports.json")):
        manifest = json.loads(path.read_text())
        if manifest["family"] != FAMILY:
            raise ValueError(f"Wrong family manifest: {path}")
        for part in manifest["parts"]:
            mesh = path.parent / part["stl"]
            measured = digest(mesh)
            if measured != part["stl_sha256"]:
                raise ValueError(f"Changed source STL: {mesh}")
            exports[(manifest["variant"], part["name"])] = {
                "export": part, "manifest_sha256": digest(path), "mesh_sha256": measured}
    if not exports:
        raise ValueError(f"No export manifests in {args.models}")
    slices = {}
    for path in sorted(args.slicing.glob(f"{FAMILY}--*.json")):
        receipt = json.loads(path.read_text())
        if "gcode_sha256" not in receipt:
            continue
        key = (receipt["variant"], receipt["part"])
        if key not in exports:
            raise ValueError(f"Slice has no current exported model: {path}")
        gcode = path.with_suffix(".gcode")
        if digest(gcode) != receipt["gcode_sha256"]:
            raise ValueError(f"Changed G-code: {gcode}")
        if receipt["source_stl_sha256"] != exports[key]["mesh_sha256"]:
            raise ValueError(f"Slice does not match current STL: {path}")
        mode = bool(receipt["supports_enabled"])
        full_key = (*key, mode)
        if full_key in slices:
            raise ValueError(f"Duplicate slice receipt for {full_key}")
        slices[full_key] = {"receipt": receipt, "gcode": gcode, **exports[key]}
    missing = sorted(key for key in exports if (*key, False) not in slices)
    if missing:
        raise ValueError(f"Missing ordinary slices: {missing}")
    for key in TARGETS:
        if (*key, False) not in slices:
            raise ValueError(f"Missing critical review part: {key}")
    args.output.mkdir(parents=True, exist_ok=True)
    return slices


def provenance(args, slices):
    return {
        "source_run": args.source_run,
        "execution_commit": os.environ.get("GITHUB_SHA"),
        "review_script_sha256": digest(Path(__file__)),
        "parser_sha256": digest(ROOT / "tools/slice_fabrication.py"),
        "authenticated_actual_slices": [{
            "variant": key[0], "part": key[1], "supports_enabled": key[2],
            "stl_sha256": item["mesh_sha256"],
            "exports_sha256": item["manifest_sha256"],
            "gcode_sha256": item["receipt"]["gcode_sha256"],
            "profile_sha256": item["receipt"]["profile_sha256"],
            "slicer_version": item["receipt"]["slicer_version"],
            "support_path_mm": item["receipt"]["support_deposited_path_length_mm"]
        } for key, item in sorted(slices.items())]}


def parse_layers(item):
    measured, moves = SLICER.parse_gcode(item["gcode"])
    layers = {}
    for move in moves:
        layers.setdefault(round(float(move["end"][2]), 4), []).append(move)
    if measured["gcode_sha256"] != item["receipt"]["gcode_sha256"]:
        raise ValueError("G-code changed while being parsed")
    return layers


def plot_paths(ax, selected):
    groups = {}
    for move in selected:
        groups.setdefault(move["role"], []).append([move["start"][:2], move["end"][:2]])
    for role, lines in groups.items():
        lower = role.lower()
        color = "#b52b27" if "support" in lower else "#d88714" if "bridge" in lower else "#05616b" if "external" in lower else "#5c8289"
        ax.add_collection(LineCollection(lines, colors=color, linewidths=.45, alpha=.95))
    ax.autoscale()
    ax.set_aspect("equal")
    ax.tick_params(labelsize=7)
    ax.set_facecolor("#f4f7f8")


def target_heights(part, item, levels):
    meta = item["export"]["metadata"]
    dz = levels[1] - levels[0] if len(levels) > 1 else levels[0]
    if part == "dense-ligament-coupon-face-down":
        pocket = meta["pockets"][0]
        top = float(meta["inspection_transform"]["translate_z_mm"])
        taper_start = top - pocket["floor_z_mm"]
        taper = pocket["exit_taper_height_mm"]
        return [levels[0], levels[min(1, len(levels)-1)], taper_start-dz,
                taper_start+dz, taper_start+.6*taper, taper_start+taper+dz/3]
    if part == "access-rail":
        pocket = meta["pockets"][0]
        base = pocket["floor_z_mm"]
        heights = meta["row_heights_mm"]
        return [levels[0], base-pocket["exit_taper_height_mm"], base-.08,
                base+.16, heights[0]-.16, heights[-1]-dz]
    # The dock floor is the seating reference encoded by the exported assembly.
    floor = meta["assembly"]["cassette_seating_z_mm"]
    high = item["export"]["cad"]["bounds_mm"][1][2]
    return [levels[0], floor-dz, floor, floor+dz, (floor+high)/2, high-.2]


def dense_web_review(args, item, first_layer, z):
    """Estimate the deposited footprint using actual per-move WIDTH annotations."""
    meta = item["export"]["metadata"]
    transform = meta["inspection_transform"]
    if abs(transform["rotate_x_degrees"]-180) > 1e-6:
        raise ValueError("Dense face-down review expects the declared 180 degree X rotation")
    command = item["receipt"]["command"]
    if "--center" not in command:
        raise ValueError("Cannot map web probes without the actual slicer centering command")
    center = [float(v) for v in command[command.index("--center")+1].split(",")]
    bounds = item["export"]["cad"]["bounds_mm"]
    offset = [center[i]-(bounds[0][i]+bounds[1][i])/2 for i in range(2)]
    points = [(f["centre_floor_xy_mm"][0]+offset[0],
               -f["centre_floor_xy_mm"][1]+offset[1]) for f in meta["pockets"]]
    ys = sorted(set(round(point[1], 6) for point in points))
    upper = sorted(p for p in points if abs(p[1]-ys[-1]) < 1e-5)
    mid_y = ys[len(ys)//2]
    middle = sorted(p for p in points if abs(p[1]-mid_y) < 1e-5)
    if len(upper) < 2 or len(middle) < 2:
        raise ValueError("Dense web review requires at least two pockets in the selected rows")
    pairs = [("Outer row horizontal web", upper[0], upper[1]),
             ("Middle row horizontal web", middle[0], middle[1])]
    views = [(name, (np.array(a)+np.array(b))/2) for name, a, b in pairs]
    views.append(("Diagonal web", (np.array(upper[1])+np.array(middle[0]))/2))
    swept = unary_union([LineString([m["start"][:2], m["end"][:2]]).buffer(
        m["width_mm"]/2, quad_segs=8) for m in first_layer])
    polygons = list(swept.geoms) if hasattr(swept, "geoms") else [swept]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, (label, (cx, cy)) in zip(axes, views):
        for poly in polygons:
            ax.add_patch(PatchPolygon(np.array(poly.exterior.coords), facecolor="#85b8bf", edgecolor="none"))
            for hole in poly.interiors:
                ax.add_patch(PatchPolygon(np.array(hole.coords), facecolor="white", edgecolor="none"))
        plot_paths(ax, first_layer)
        ax.set_xlim(cx-3, cx+3); ax.set_ylim(cy-3, cy+3)
        ax.set_title(f"{label}\nZ={z:.2f} mm", fontsize=10); ax.set_facecolor("white")
    fig.suptitle("Face-down dense coupon: actual first-layer centerlines + annotated-width sweep\nApproximate bead footprint; physical fusion and plate finish require a printed coupon", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, .88))
    fig.savefig(args.output / "face-down-first-layer-web-zoom.png", dpi=120)
    plt.close(fig)
    probes = []
    for name, a, b in pairs:
        result = swept.intersection(LineString([a, b]))
        segments = list(result.geoms) if hasattr(result, "geoms") else [result]
        probes.append({"location": name, "probe_xy_mm": [a, b],
                       "intersected_annotated_bead_intervals_xy_mm": [
                           [list(s.coords[0]), list(s.coords[-1])] for s in segments if not s.is_empty],
                       "covered_length_mm": result.length})
    return {"status": "ESTIMATE_NOT_PHYSICAL_PRINT", "connected_components": len(polygons),
            "estimated_footprint_connected": len(polygons) == 1,
            "holes_including_small_seam_or_fill_gaps": sum(len(p.interiors) for p in polygons),
            "probes": probes}


def main():
    args = arguments()
    slices = load_inputs(args)
    summary = {"status": "ACTUAL_GCODE_TARGETS_EXTRACTED", **provenance(args, slices),
               "scope": "Actual centerline plots and annotated-width estimates for review; no physical qualification or automated visual acceptance.",
               "parts": []}
    for variant, part in TARGETS:
        item = slices[(variant, part, False)]
        layers = parse_layers(item); levels = sorted(layers)
        picks = [min(levels, key=lambda z: abs(z-v)) for v in target_heights(part, item, levels)]
        fig, axes = plt.subplots(2, 3, figsize=(12, 8), squeeze=False)
        measurements = []
        for ax, z in zip(axes.flat, picks):
            selected = layers[z]; plot_paths(ax, selected)
            ax.set_title(f"Layer {levels.index(z)+1}: Z={z:.2f} mm", fontsize=10)
            roles = {}
            for move in selected:
                roles[move["role"]] = roles.get(move["role"], 0) + move["xy_length_mm"]
            measurements.append({"z_mm": z, "layer_number": levels.index(z)+1,
                                 "role_path_length_mm": roles, "extruding_moves": len(selected),
                                 "annotated_width_min_max_mm": [min(m["width_mm"] for m in selected), max(m["width_mm"] for m in selected)]})
        fig.suptitle(part+" — targeted actual slicer layers\nTeal exterior, gray interior, amber bridge, red support; centerlines", fontsize=12)
        fig.tight_layout(rect=(0, 0, 1, .93))
        fig.savefig(args.output / f"{part}-target-layers.png", dpi=110); plt.close(fig)
        bridge_layers = []
        for z in levels:
            bridges = [m for m in layers[z] if "bridge" in m["role"].lower()]
            if bridges:
                bridge_layers.append({"z_mm": z, "length_mm": sum(m["xy_length_mm"] for m in bridges),
                                      "maximum_single_move_mm": max(m["xy_length_mm"] for m in bridges), "moves": len(bridges)})
        receipt = item["receipt"]
        row = {"variant": variant, "part": part, "gcode_sha256": receipt["gcode_sha256"],
               "source_stl_sha256": receipt["source_stl_sha256"], "profile_sha256": receipt["profile_sha256"],
               "selected_layers": measurements, "bridge_layers": bridge_layers,
               "support_path_mm": receipt["support_deposited_path_length_mm"],
               "mass_estimate_g": receipt["slicer_filament_used_g"], "time_estimate": receipt["slicer_estimated_time"]}
        if part == "dense-ligament-coupon-face-down":
            row["first_layer_annotated_bead_sweep"] = dense_web_review(args, item, layers[levels[0]], levels[0])
        summary["parts"].append(row)
        print(f"REVIEW_TARGETS {part}: {picks}", flush=True)
        del layers; gc.collect()
    (args.output / "actual-toolpaths-review-data.json").write_text(json.dumps(summary, indent=2)+"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
