#!/usr/bin/env python3
"""Bounded-memory review plots from actual, hash-verified Industrial Deskware G-code.

No slicer is run here. Plots show commanded extrusion centrelines, not measured
plastic bead footprints. Bridge-role segments include internal infill closures.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def moves(path):
    xyz, e, re, rxyz, role, width = [0., 0., 0.], 0., False, False, "unclassified", .66
    for raw in path.open():
        if raw.startswith(";TYPE:"):
            role = raw.split(":", 1)[1].strip()
        elif raw.startswith(";WIDTH:"):
            width = float(raw.split(":", 1)[1])
        words = raw.split(";", 1)[0].split()
        if not words:
            continue
        cmd, values = words[0], {}
        for word in words[1:]:
            try:
                values[word[0]] = float(word[1:])
            except (ValueError, IndexError):
                pass
        if cmd == "M83": re = True
        elif cmd == "M82": re = False
        elif cmd == "G91": rxyz = True
        elif cmd == "G90": rxyz = False
        elif cmd == "G92":
            e = values.get("E", e)
            xyz = [values.get(c, xyz[k]) for k, c in enumerate("XYZ")]
        elif cmd in ("G0", "G1"):
            nxt = [xyz[k]+values.get(c, 0) if rxyz else values.get(c, xyz[k])
                   for k, c in enumerate("XYZ")]
            de = values.get("E", 0) if re else values.get("E", e)-e
            if "E" in values: e = e+values["E"] if re else values["E"]
            length = math.hypot(nxt[0]-xyz[0], nxt[1]-xyz[1])
            if de > 1e-7 and length > 1e-6:
                yield (tuple(xyz), tuple(nxt), role, length, width)
            xyz = nxt
        elif cmd in ("G2", "G3"):
            raise ValueError("Arc extrusion requires a dedicated arc parser")


def colour(role):
    role = role.lower()
    return ("#bd3329" if "support" in role else "#d48d20" if "bridge" in role
            else "#8a44a4" if "overhang" in role else "#126c78" if "external" in role
            else "#6b8d92")


def plot(ax, values, title, roi=None, background=None):
    if background:
        ax.add_collection(LineCollection([[m[0][:2], m[1][:2]] for m in background],
                                        colors="#c6cdd0", linewidths=.35))
    groups = defaultdict(list)
    for m in values:
        groups[m[2]].append([m[0][:2], m[1][:2]])
    for role, lines in groups.items():
        ax.add_collection(LineCollection(lines, colors=colour(role), linewidths=.65 if roi else .35))
    if roi:
        ax.set_xlim(roi[0], roi[2]); ax.set_ylim(roi[1], roi[3])
    else:
        ax.autoscale(); ax.margins(.04)
    ax.set_aspect("equal"); ax.set_title(title, fontsize=9)
    ax.tick_params(labelsize=7); ax.set_facecolor("#f4f7f8")


def grid(path, rows, mode):
    fig, axes = plt.subplots(4, 3, figsize=(16, 16), squeeze=False)
    for ax, row in zip(axes.flat, rows):
        vals = row[mode]
        title = row["part"]
        if mode == "supports":
            title += f"\nSupport probe: {row['support_length']:.3f} mm path"
        elif mode == "bridge_context":
            title += f"\nHighest bridge-role layer Z={row['bridge_z']}"
        else:
            title += f"\nFirst extrusion layer Z={row['first_z']:.2f} mm"
        plot(ax, vals, title, background=row["first"] if mode == "supports" else None)
    for ax in list(axes.flat)[len(rows):]: ax.axis("off")
    fig.suptitle("Actual verified slicer centrelines — teal exterior, amber bridge role, red support, violet overhang\n"
                 "Bridge labels include internal infill closures; no unsupported-span or physical-print claim.", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig(path, dpi=125); plt.close(fig)


def clipped_segment(a, b, rect):
    t0, t1 = 0., 1.
    for k in (0, 1):
        delta = b[k]-a[k]
        lo, hi = rect[k], rect[k+2]
        if abs(delta) < 1e-12:
            if not lo <= a[k] <= hi: return None
        else:
            u, v = sorted(((lo-a[k])/delta, (hi-a[k])/delta))
            t0, t1 = max(t0, u), min(t1, v)
            if t0 >= t1: return None
    return ([a[k]+t0*(b[k]-a[k]) for k in (0, 1)],
            [a[k]+t1*(b[k]-a[k]) for k in (0, 1)])


def critical_plot(path, part, label, zs, selected, roi):
    fig, axes = plt.subplots(2, 3, figsize=(16, 7), squeeze=False)
    metrics = []
    centre = (roi[0]+roi[2])/2
    centre_roi = [centre-8, roi[1], centre+8, roi[3]]
    for ax, z in zip(axes.flat, zs):
        vals = selected[z]
        plot(ax, vals, f"Deposition Z={z:.3f} mm", roi=roi)
        lengths, outer_y = defaultdict(float), []
        for a, b, role, _, _ in vals:
            segment = clipped_segment(a, b, roi)
            if segment:
                lengths[role] += math.dist(*segment)
            inner = clipped_segment(a, b, centre_roi)
            if inner and "external" in role.lower():
                outer_y += [inner[0][1], inner[1][1]]
        metrics.append({"deposition_z_mm":z,"clipped_path_by_role_mm":dict(lengths),
                        "central_window_minimum_exterior_centreline_y_mm":min(outer_y) if outer_y else None})
    for ax in list(axes.flat)[len(zs):]: ax.axis("off")
    fig.suptitle(part+" — "+label+"\nActual G-code centrelines; amber bridge, red support, violet overhang. Coordinates in mm.", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, .91)); fig.savefig(path, dpi=145); plt.close(fig)
    return metrics


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", type=Path, required=True)
    ap.add_argument("--slicing", type=Path, required=True)
    ap.add_argument("--summary", type=Path,
                    help="Defaults to SLICING/slicing-summary-industrial-deskware.json")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--source-run", help="Optional hosted run identity for provenance")
    args = ap.parse_args(); args.output.mkdir(parents=True, exist_ok=True)
    if args.summary is None:
        args.summary = args.slicing/"slicing-summary-industrial-deskware.json"
    summary = json.loads(args.summary.read_text())
    require(summary["status"] == "SLICED", "Source slicing summary did not pass")
    outputs, defaults, probes = [], [], []
    for item in summary["parts"]:
        if item["family"] != "industrial-deskware": continue
        part, variant, probe = item["part"], item["variant"], item["supports_enabled"]
        slug = "--".join((item["family"],variant,part)) + ("--support-probe" if probe else "")
        source, code = args.models/variant/(part+".stl"), args.slicing/(slug+".gcode")
        require(sha(source) == item["source_stl_sha256"], "Mesh identity changed: "+part)
        require(sha(code) == item["gcode_sha256"], "G-code identity changed: "+slug)
        first, supports, model_zs, roles = [], [], set(), defaultdict(float)
        first_z, bridge_z, support_zs = None, None, []
        for m in moves(code):
            z = round(m[1][2], 4)
            if first_z is None: first_z = z
            if z == first_z: first.append(m)
            roles[m[2]] += m[3]
            if "support" in m[2].lower():
                supports.append(m); support_zs.append(z)
            else:
                model_zs.add(z)
            if "bridge" in m[2].lower(): bridge_z = max(z, bridge_z or z)
        support_length = sum(v for k,v in roles.items() if "support" in k.lower())
        bridge_length = sum(v for k,v in roles.items() if "bridge" in k.lower())
        require(abs(support_length-item["support_deposited_path_length_mm"]) < .01,
                "Independent support-path measurement disagrees with slicer receipt: "+slug)
        require(abs(bridge_length-item["bridge_deposited_path_length_mm"]) < .01,
                "Independent bridge-role measurement disagrees with slicer receipt: "+slug)
        row = {"part":part,"variant":variant,"supports_enabled":probe,
               "source_stl_sha256":sha(source),"gcode_sha256":sha(code),
               "first_deposition_z_mm":first_z,"support_path_mm":support_length,
               "support_z_range_mm":[min(support_zs),max(support_zs)] if support_zs else None,
               "bridge_role_path_mm":bridge_length,"highest_bridge_role_z_mm":bridge_z,
               "path_by_role_mm":dict(roles)}
        if supports:
            points = [v for m in supports for v in m[:2]]
            row["support_path_bounds_mm"] = [[min(v[k] for v in points) for k in range(3)],
                                             [max(v[k] for v in points) for k in range(3)]]
        plans, selected = {}, defaultdict(list)
        params = json.loads((args.models/variant/"params.json").read_text())
        if variant == "cartridge-station" and part != "cartridge-receiver" and not probe:
            command = item["command"]
            cx,cy = map(float,command[command.index("--center")+1].split(","))
            flat_end = params.get("label_bottom",16)+params.get("label_flat_height",7)
            roof_end = flat_end+params.get("label_roof_rise",0)
            targets = ([flat_end-.48,flat_end-.24,flat_end,flat_end+.24,flat_end+.48,flat_end+.72]
                       if roof_end == flat_end else
                       [flat_end-.24,flat_end+.24,flat_end+.48,flat_end+.72,roof_end,roof_end+.24])
            lip0 = params["cartridge_height"]-params["lip_projection"]-1.8
            lip1 = params["cartridge_height"]-1.8
            lip_targets = [lip0-.24,lip0+.24,lip0+.48,lip0+.72,lip1,lip1+.24]
            available = sorted(model_zs)
            near = lambda values: sorted(set(min(available,key=lambda z:abs(z-v)) for v in values))
            front = cy-params["cartridge_depth"]/2
            half_window = params.get("label_width",24)/2+5
            plans = {"label-roof":{"z":near(targets),"targets":targets,
                                   "cad_transition_z_mm":[flat_end,roof_end],
                                   "roi":[cx-half_window,front-2.5,cx+half_window,front+6.5]},
                     "lift-lip":{"z":near(lip_targets),"targets":lip_targets,
                                 "cad_transition_z_mm":[lip0,lip1],
                                 "roi":[cx-half_window,front-3.0,cx+half_window,front+6.0]}}
        wanted = {z for p in plans.values() for z in p["z"]}
        if bridge_z is not None and not probe: wanted.add(bridge_z)
        for m in moves(code):
            z = round(m[1][2],4)
            if z in wanted: selected[z].append(m)
        critical = {}
        for label, plan in plans.items():
            image = args.output/(part+"--"+label+".png")
            measurements = critical_plot(image,part,label,plan["z"],selected,plan["roi"])
            critical[label] = {"image":image.name,"image_sha256":sha(image),
                               "roi_xy_mm":plan["roi"],
                               "cad_transition_z_mm":plan["cad_transition_z_mm"],
                               "requested_deposition_z_mm":plan["targets"],"layers":measurements}
        row["critical_views"] = critical
        view = {"part":part,"first":first,"supports":supports,"first_z":first_z,
                "support_length":support_length,"bridge_z":bridge_z,
                "bridge_context":selected[bridge_z] if bridge_z is not None else first}
        (probes if probe else defaults).append(view)
        outputs.append(row)
        print(part,"support_probe="+str(probe),"support_path_mm="+str(round(support_length,4)),flush=True)
    require(len(defaults) == len(probes) == 11,
            "Review requires all eleven printable parts and eleven support probes")
    grid(args.output/"all-parts-first-layers.png",defaults,"first")
    grid(args.output/"all-parts-automatic-support-probes.png",probes,"supports")
    grid(args.output/"all-parts-highest-bridge-role-layers.png",defaults,"bridge_context")
    result = {"status":"REVIEW_PLOTS_GENERATED","family":"industrial-deskware",
              "slicer_version":summary["slicer_version"],"profile_sha256":summary["profile_sha256"],
              "summary_sha256":sha(args.summary),"review_script_sha256":sha(Path(__file__)),
              "source_run":args.source_run,
              "overview_images_sha256":{name:sha(args.output/name) for name in
                  ("all-parts-first-layers.png","all-parts-automatic-support-probes.png",
                   "all-parts-highest-bridge-role-layers.png")},
              "actual_gcode_cases":len(outputs),"parts":outputs,
              "scope":"Actual commanded extrusion centrelines; bridge roles include internal infill closures. Manual findings are separate; physical print/fit/strength remain unqualified."}
    (args.output/"toolpath-review.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
