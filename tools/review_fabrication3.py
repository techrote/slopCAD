#!/usr/bin/env python3
"""Extract authenticated critical actual layers and actual exported-mesh sections."""
from __future__ import annotations
import argparse,bisect,hashlib,json,os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
import trimesh
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
from slice_fabrication3 import parse_gcode
from fablib import load_mesh,planar_surface

ROOT=Path(__file__).resolve().parents[1]
FAMILIES=("tool-handling-systems","layout-assist-fixtures","finishing-bench-systems")
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)

def layer_moves(moves,z):
    return [m for m in moves if abs(float(m["end"][2])-z)<1e-4]
def draw_sheet(path,levels,moves,all_levels,title):
    cols=3;rows=(len(levels)+2)//3
    fig,axes=plt.subplots(rows,cols,figsize=(15,4*rows),squeeze=False)
    for ax,(z,label) in zip(axes.flat,levels):
        idx=all_levels.index(z)
        if idx:
            prior=layer_moves(moves,all_levels[idx-1])
            ax.add_collection(LineCollection([[m["start"][:2],m["end"][:2]] for m in prior],
                                             colors="#cad2d5",linewidths=.7,alpha=.65))
        groups={}
        for m in layer_moves(moves,z):
            groups.setdefault(m["role"],[]).append([m["start"][:2],m["end"][:2]])
        for role,lines in groups.items():
            k=role.lower()
            color="#ba382c" if "support" in k else "#ce8c21" if "bridge" in k else "#176c78" if "external" in k else "#537e86"
            ax.add_collection(LineCollection(lines,colors=color,linewidths=.55))
        ax.autoscale();ax.set_aspect("equal");ax.set_facecolor("#f3f7f8")
        ax.set_title(f"{label}\nDeposited Z={z:.3f} mm",fontsize=9)
        ax.tick_params(labelsize=7)
    for ax in list(axes.flat)[len(levels):]:ax.axis("off")
    fig.suptitle(title+"\nActual paths; pale grey is preceding deposition, amber bridge role, red support",fontsize=12)
    fig.tight_layout(rect=(0,0,1,.94));fig.savefig(path,dpi=110);plt.close(fig)

def section_sheet(mesh,heights,path,title):
    levels=sorted(set([min(.12,float(mesh.bounds[1,2])*.1),
                       float(mesh.bounds[1,2])/2,
                       max(.001,float(mesh.bounds[1,2])-.12),
                       *[max(.001,min(float(z)-.001,float(mesh.bounds[1,2])-.001)) for z in heights]]))
    levels=levels[:12]
    cols=3;rows=(len(levels)+2)//3
    fig,axes=plt.subplots(rows,cols,figsize=(12,3.5*rows),squeeze=False)
    for ax,z in zip(axes.flat,levels):
        sec=mesh.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
        if sec is not None:
            for loop in sec.discrete:ax.plot(loop[:,0],loop[:,1],color="#176c78",linewidth=.8)
        ax.set_aspect("equal");ax.set_title(f"Actual STL / Z={z:.3f} mm",fontsize=9)
        ax.tick_params(labelsize=7);ax.set_xlabel("X / mm",fontsize=8);ax.set_ylabel("Y / mm",fontsize=8)
    for ax in list(axes.flat)[len(levels):]:ax.axis("off")
    fig.suptitle(title,fontsize=12);fig.tight_layout(rect=(0,0,1,.96))
    fig.savefig(path);plt.close(fig)
    return levels

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family",choices=FAMILIES,required=True)
    ap.add_argument("--root",type=Path,default=ROOT/"projects")
    ap.add_argument("--slicing",type=Path,default=ROOT/"build/industrial-fabrication-003/slicing")
    ap.add_argument("--output",type=Path,default=ROOT/"build/industrial-fabrication-003/review")
    args=ap.parse_args()
    out=args.output/args.family;out.mkdir(parents=True,exist_ok=True)
    summary=json.loads((args.slicing/f"slicing-summary-{args.family}.json").read_text())
    require(summary["status"]=="SLICED","Actual completed slices required")
    manifests={};parts={}
    for m in sorted((args.root/args.family).glob("*/exports.json")):
        d=json.loads(m.read_text());manifests[d["variant"]]=digest(m)
        for p in d["parts"]:parts[(d["variant"],p["name"])]=(m.parent,p)
    require(bool(parts),"No current parts to review")
    seen=set();records=[]
    for entry in summary["parts"]:
        require(entry["family"]==args.family,"Unexpected family")
        key=(entry["variant"],entry["part"]);directory,part=parts[key]
        source=directory/part["stl"];mode=entry["supports_enabled"]
        slug="--".join((args.family,*key))+("--support-probe" if mode else "")
        gcode=args.slicing/(slug+".gcode")
        require(digest(source)==entry["source_stl_sha256"]==part["stl_sha256"],"Different mesh in slice")
        require(digest(gcode)==entry["gcode_sha256"],"Changed G-code")
        require(entry["profile_sha256"]==digest(ROOT/"tools/slicer-evaluation-06.ini"),"Changed profile")
        if mode:
            require("--support-material" in entry["command"] and "--support-material-auto" in entry["command"],
                    "Support probe command did not enable automatic support")
        identity=(*key,mode);require(identity not in seen,"Duplicate slice")
        seen.add(identity)
        reparsed,moves=parse_gcode(gcode)
        require(abs(reparsed["support_deposited_path_length_mm"]-entry["support_deposited_path_length_mm"])<1e-5,
                "Reparsed support path disagrees")
        zs=sorted(set(round(float(m["end"][2]),4) for m in moves))
        critical=part.get("metadata",{}).get("critical_z_mm",[])
        chosen={z:"first layers" for z in zs[:3]}
        for height in critical:
            require(np.isfinite(float(height)),"Nonfinite critical height")
            i=bisect.bisect_left(zs,float(height))
            for j in (i-1,i,i+1):
                if 0<=j<len(zs):chosen[zs[j]]=f"near CAD Z={float(height):.3f}"
        by_bridge={};by_support={}
        for m in moves:
            z=round(float(m["end"][2]),4)
            if "bridge" in m["role"].lower():by_bridge[z]=by_bridge.get(z,0)+m["xy_length_mm"]
            if "support" in m["role"].lower():by_support[z]=by_support.get(z,0)+m["xy_length_mm"]
        for label,values in (("bridge-role peak",by_bridge),("support peak",by_support)):
            for z in sorted(values,key=values.get,reverse=True)[:2]:chosen[z]=label
        chosen[zs[-1]]="last deposition"
        levels=sorted(chosen.items())
        # Base plots carry every declared feature transition. Probe plots are
        # additionally retained when automatic support actually exists.
        images=[]
        if not mode or reparsed["support_deposited_path_length_mm"]>0:
            for i in range(0,len(levels),9):
                p=out/(slug+f"--critical-{i//9+1}.png")
                draw_sheet(p,levels[i:i+9],moves,zs,slug)
                images.append(p.name)
        record={"variant":key[0],"part":key[1],"supports_enabled":mode,
                "source_stl_sha256":part["stl_sha256"],"gcode_sha256":digest(gcode),
                "declared_critical_z_mm":critical,"inspected_layer_candidates":[z for z,_ in levels],
                "critical_plots":images,"support_path_mm":reparsed["support_deposited_path_length_mm"],
                "bridge_role_by_layer_mm":by_bridge,"support_by_layer_mm":by_support,
                "first_deposition_z_mm":zs[0],"last_deposition_z_mm":zs[-1],
                "scope":"Evidence extraction for visual review; bridge path length is not unsupported span"}
        if not mode:
            first=layer_moves(moves,zs[0])
            sweeps=[LineString([m["start"][:2],m["end"][:2]]).buffer(m["width_mm"]/2,cap_style=2,join_style=2)
                    for m in first if "skirt" not in m["role"].lower() and "support" not in m["role"].lower()]
            footprint=unary_union(sweeps)
            record["first_layer_estimated_bead_footprint"]={
                "components":len(footprint.geoms) if hasattr(footprint,"geoms") else 1,
                "area_mm2":float(footprint.area),
                "scope":"Swept slicer-annotated widths, not physical bead fusion or an all-layer wall proof"}
            mesh=load_mesh(source)
            svg=directory/(part["name"]+"-sections.svg")
            section_z=section_sheet(mesh,critical,svg,f"{key[0]} / {key[1]} / exported-mesh sections")
            record["section_view"]={"file":str(svg.relative_to(ROOT)),"sha256":digest(svg),"z_mm":section_z}
        records.append(record)
        print(json.dumps({"variant":key[0],"part":key[1],"support_probe":mode,
                          "support_path_mm":record["support_path_mm"],"critical_plots":len(images)}),flush=True)
        del moves
    require(seen=={(*key,mode) for key in parts for mode in (False,True)},"Missing base/support-probe cases")
    (out/"critical-layer-findings.json").write_text(json.dumps({"family":args.family,"parts":records},indent=2)+"\n")
    (out/"README.md").write_text("# Actual layer evidence\n\nThese plots use authenticated PrusaSlicer deposition. Pale grey is preceding-layer deposition; amber is a bridge role and red is support. Declared CAD transition heights are compared with adjacent deposited layers. A bridge-role segment may cross supported sparse infill. Numerical bead sweeps do not prove physical fusion. The final AI-assisted visual review and physical print qualification remain separate.\n")
    receipt=out/"feature-review-receipt.json"
    sources=[Path(__file__),ROOT/"tools/slice_fabrication3.py",ROOT/"tools/fablib.py"]
    # Bind only this extractor's outputs. Family-specific evidence is generated
    # afterwards and owns its own receipt; a recursive scan here would bind old
    # supplemental files and make a clean rerun depend on directory history.
    own_outputs={"critical-layer-findings.json","README.md"}
    own_outputs.update(name for row in records for name in row["critical_plots"])
    result={"status":"ACTUAL_GCODE_FEATURES_EXTRACTED","family":args.family,
            "source_run":os.environ.get("GITHUB_RUN_ID","local"),"source_commit":os.environ.get("GITHUB_SHA"),
            "slicer_version":summary["slicer_version"],"profile_sha256":summary["profile_sha256"],
            "production_exports_sha256":manifests,"authenticated_actual_slices":len(seen),
            "sources_sha256":{str(p.relative_to(ROOT)):digest(p) for p in sources},
            "outputs_sha256":{name:digest(out/name) for name in sorted(own_outputs)},
            "scope":"Actual critical-path extraction; no physical manufacturing certification"}
    receipt.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({"status":result["status"],"authenticated_actual_slices":len(seen)}))
if __name__=="__main__":main()
