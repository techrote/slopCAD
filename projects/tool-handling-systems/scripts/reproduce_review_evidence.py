#!/usr/bin/env python3
"""Regenerate specialist evidence and compare it with a fixed local inspection.

This program does not perform or claim a new visual review. It authenticates
current inputs, regenerates geometry/path pictures, and compares STL, pose,
profile and deposited-path identities with reviewed-identities.json.
"""
from __future__ import annotations
import argparse,hashlib,json,os,shutil,struct,sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

ROOT=Path(__file__).resolve().parents[3]
FAMILY="tool-handling-systems"
FAMILY_DIR=ROOT/"projects"/FAMILY
BUILD=ROOT/"build/industrial-fabrication-003"
SLICING=BUILD/"slicing"
REVIEW=BUILD/"review"/FAMILY
OUT=REVIEW/"specialist-details"
BASELINE=Path(__file__).with_name("reviewed-identities.json")
sys.path.insert(0,str(ROOT/"tools"))
from slice_fabrication3 import parse_gcode
from render_fabrication3 import render

CASES=[
 ("carousel-nut-backing","turntable-collet-carousel","carousel-base",True,[.24,3.12,3.36,3.6,3.84,4.08,6,6.24,8.16],(194,206,194,206),"Actual underside nut pocket, backing roof and through-bore"),
 ("spanner-waist-cheeks","graduated-spanner-gallery","spanner-gallery",False,[.24,3.84,4.08,17.76,18,18.24,18.48,20.88,21.12],(270,298,236,248),"Largest waist rest: floor, seat and 3.2 mm cheeks"),
 ("guard-window-roof","indexed-file-guard","guard-body",True,[.24,6.24,100.8,101.04,101.28,106.307,107.76,108,108.24],(203,226,184,216),"Actual body key port and support under its closure"),
 ("guard-extension-roofs","indexed-file-guard","guard-extension",True,[.24,63.36,69.84,70.08,83.28,90,103.2,109.92,110.16],(202,224,186,214),"Actual three extension key ports and closure layers"),
 ("suspension-root-and-tongue","t-handle-suspension-dock","suspension-base",False,[.24,5.76,6,6.24,6.48,12,19.44,19.68,19.92],(264,309,184,216),"Actual root socket floor and 6 mm receiver walls")]
MODEL_VIEWS=[("graduated-spanner-gallery",False),("t-handle-suspension-dock",True),
             ("turntable-collet-carousel",True),("indexed-file-guard",True),("mechanism-fit-coupons",False)]
IDENTITY_SCHEMA="slopcad-deposited-path-v1"
IDENTITY_SCOPE=("Ordered extruding XY moves: start XYZ, end XYZ, positive E delta and annotated extrusion width rounded to 0.000001, plus exact role strings. "
                "Comments, filenames, timestamps, feedrates, non-extruding travel/retractions and machine startup are not part of this visual-path identity. "
                "The slicer profile is bound separately. This is not a full machine-command or physical-process equivalence claim.")

def require(ok,message):
    if not ok:raise ValueError(message)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def rel(path):return str(Path(path).relative_to(ROOT))
def write(path,value):Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")
def json_sha(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def slug(variant,part,probe):return f"{FAMILY}--{variant}--{part}"+("--support-probe" if probe else "")
def part_identity(row):
    return {"stl_sha256":row["stl_sha256"],"quantity":row["metadata"]["quantity"],
            "assembly_poses":row["metadata"]["assembly_poses"],"print_orientation":row["metadata"]["print_orientation"]}
def deposition_identity(moves):
    h=hashlib.sha256((IDENTITY_SCHEMA+"\0").encode())
    for move in moves:
        raw=[*move["start"],*move["end"],move["extrusion_mm"],move["width_mm"]]
        values=[0. if abs(float(v))<.0000005 else round(float(v),6) for v in raw]
        h.update(struct.pack("<8d",*values));h.update(move["role"].encode());h.update(b"\0")
    return h.hexdigest()
def draw_moves(ax,moves,linewidth=.75):
    grouped={}
    for move in moves:grouped.setdefault(move["role"],[]).append([move["start"][:2],move["end"][:2]])
    for role,segments in grouped.items():
        key=role.lower();colour="#bd3829" if "support" in key else "#ce8c21" if "bridge" in key else "#176c78" if "external" in key else "#537e86"
        ax.add_collection(LineCollection(segments,colors=colour,linewidths=linewidth))
    ax.set_facecolor("#f3f7f8");ax.set_aspect("equal")

def detail_plot(case,moves,gcode,identity):
    name,variant,part,probe,targets,bounds,title=case
    zs=sorted(set(round(float(m["end"][2]),4) for m in moves))
    selected=[min(zs,key=lambda z:abs(z-t)) for t in targets]
    fig,axes=plt.subplots(3,3,figsize=(14,12))
    for ax,z in zip(axes.flat,selected):
        i=zs.index(z)
        if i:
            prior=[m for m in moves if abs(float(m["end"][2])-zs[i-1])<1e-4]
            ax.add_collection(LineCollection([[m["start"][:2],m["end"][:2]] for m in prior],colors="#c8d2d5",linewidths=1.1))
        current=[m for m in moves if abs(float(m["end"][2])-z)<1e-4]
        draw_moves(ax,current,1.15)
        ax.set_xlim(bounds[:2]);ax.set_ylim(bounds[2:]);ax.set_title(f"Actual deposited Z={z:.3f} mm",fontsize=10)
        ax.set_xlabel("Slicer X / mm");ax.set_ylabel("Slicer Y / mm")
    fig.suptitle(title+"\nFinal STL / real PrusaSlicer paths: teal exterior, amber bridge role, red support, grey preceding layer",fontsize=12)
    fig.tight_layout(rect=(0,0,1,.95));dest=OUT/(name+".png");fig.savefig(dest,dpi=140);plt.close(fig)
    return {"image":rel(dest),"image_sha256":sha(dest),"gcode":rel(gcode),"gcode_sha256":sha(gcode),
        "deposited_path_sha256":identity,"selected_deposition_z_mm":selected,"display_bounds_xy_mm":bounds,
        "scope":"Magnified actual deposited centreline paths; graphical line width is not a bead-fusion simulation."}

def first_layer_sheets(first_layers):
    records=[]
    for page in range(0,len(first_layers),4):
        fig,axes=plt.subplots(2,2,figsize=(13.2,11.1));members=[]
        for ax,(entry,moves,identity) in zip(axes.flat,first_layers[page:page+4]):
            draw_moves(ax,moves,.6);ax.autoscale();z=float(moves[0]["end"][2])
            ax.set_title(entry["part"]+f"\nActual first deposition Z={z:.3f} mm",fontsize=11)
            ax.set_xlabel("Slicer X / mm");ax.set_ylabel("Slicer Y / mm");ax.tick_params(labelsize=8)
            members.append({"variant":entry["variant"],"part":entry["part"],"gcode_sha256":entry["gcode_sha256"],
                            "first_layer_deposited_path_sha256":deposition_identity(moves),"all_deposited_paths_sha256":identity,"first_deposition_z_mm":z})
        for ax in list(axes.flat)[len(first_layers[page:page+4]):]:ax.axis("off")
        fig.suptitle("Actual first-layer toolpaths / base slices\nRegenerated evidence; no new visual-review claim",fontsize=13)
        fig.tight_layout(rect=(0,0,1,.94),h_pad=4.0,w_pad=4.0);dest=OUT/f"first-layers-{page//4+1}.png";fig.savefig(dest,dpi=120);plt.close(fig)
        records.append({"image":rel(dest),"image_sha256":sha(dest),"members":members,
                        "scope":"Complete first-layer deposition redrawn directly from authenticated G-code; no screenshot cropping."})
    return records

def authenticate_inputs():
    summary=json.loads((SLICING/f"slicing-summary-{FAMILY}.json").read_text())
    review=json.loads((REVIEW/"feature-review-receipt.json").read_text())
    require(summary["status"]=="SLICED","Completed actual slices required")
    require(review["status"]=="ACTUAL_GCODE_FEATURES_EXTRACTED","Standard critical-layer extraction required first")
    for name,digest in review["sources_sha256"].items():require(sha(ROOT/name)==digest,f"Changed standard-review source: {name}")
    for name,digest in review["outputs_sha256"].items():require(sha(REVIEW/name)==digest,f"Changed standard critical evidence: {name}")
    manifests={};parts={};sources={}
    for manifest in sorted(FAMILY_DIR.glob("*/exports.json")):
        data=json.loads(manifest.read_text());variant=data["variant"];manifests[variant]=manifest
        require(review["production_exports_sha256"].get(variant)==sha(manifest),"Standard review uses different production exports")
        for filename in ("validation.json","family-validation.json"):
            receipt=json.loads((manifest.parent/filename).read_text())
            require(receipt["status"]=="PASS" and receipt["exports_sha256"]==sha(manifest),f"Invalid current geometry receipt: {variant}/{filename}")
        for name,digest in data["sources_sha256"].items():
            require(sha(ROOT/name)==digest,f"Changed CAD/export source: {name}");sources[name]=digest
        for row in data["parts"]:
            require(sha(manifest.parent/row["stl"])==row["stl_sha256"],"Changed current STL")
            require(sha(manifest.parent/row["step"])==row["step_sha256"],"Changed current STEP")
            parts[(variant,row["name"])]=row
    expected={(v,n,mode) for v,n in parts for mode in (False,True)}
    actual={(x["variant"],x["part"],x["supports_enabled"]) for x in summary["parts"]}
    require(actual==expected and len(summary["parts"])==len(expected)==36,"Expected exactly 18 base slices and 18 support probes")
    return summary,review,manifests,parts,sources

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-local-identities",action="store_true",help="Fail if current STL/poses/profile/deposition differ from fixed locally reviewed identities")
    parser.add_argument("--clean-output",action="store_true",help="Optional reset of only generated specialist-details; not required for normal regeneration")
    args=parser.parse_args()
    if args.clean_output:
        if OUT.exists():shutil.rmtree(OUT)
        print("Removed generated specialist-details; source and standard evidence unchanged.");return 0
    summary,standard,manifests,parts,sources=authenticate_inputs()
    baseline=json.loads(BASELINE.read_text());require(baseline["identity_schema"]==IDENTITY_SCHEMA,"Different local path-identity scheme")
    OUT.mkdir(parents=True,exist_ok=True)
    # Remove only our superseded, no-longer-referenced manual build helpers.
    for name in ("render-interface-details.py","first-layer-crops-receipt.json"):
        path=OUT/name
        if path.exists():path.unlink()
    mismatches=[];raw_differences=[];current_parts={f"{v}/{n}":part_identity(p) for (v,n),p in parts.items()}
    if current_parts!=baseline["part_identities"]:mismatches.append("STL, quantity, assembly pose or print orientation changed")
    if sources!=baseline["cad_sources_sha256"]:mismatches.append("CAD/export source identities changed")
    profile=ROOT/"tools/slicer-evaluation-06.ini"
    if sha(profile)!=baseline["profile_sha256"]:mismatches.append("Slicer profile changed")
    detail_cases={(c[1],c[2],c[3]):c for c in CASES};details=[];first=[];path_records=[]
    for entry in summary["parts"]:
        key=(entry["variant"],entry["part"],entry["supports_enabled"]);name=slug(*key);gcode=SLICING/(name+".gcode")
        require(sha(gcode)==entry["gcode_sha256"],f"Changed G-code: {name}")
        require(entry["source_stl_sha256"]==parts[key[:2]]["stl_sha256"],"Slice uses a different STL")
        require(entry["profile_sha256"]==sha(profile),"Slice uses a different profile")
        if key[2]:require("--support-material" in entry["command"] and "--support-material-auto" in entry["command"],"Automatic support probe was not enabled")
        parsed,moves=parse_gcode(gcode)
        require(abs(parsed["support_deposited_path_length_mm"]-entry["support_deposited_path_length_mm"])<1e-5,"Support deposition does not match current slicer receipt")
        identity=deposition_identity(moves);old=baseline["slices"].get(name)
        matched=old is not None and old["deposited_path_sha256"]==identity
        if not matched:mismatches.append(f"Deposited path changed: {name}")
        if old is not None and old["local_gcode_sha256"]!=sha(gcode):raw_differences.append(name)
        path_records.append({"slug":name,"gcode_sha256":sha(gcode),"deposited_path_sha256":identity,
            "matches_local_deposited_path":matched,"local_inspection_scope":old.get("local_inspection_scope",[]) if old else [],
            "source_stl_sha256":entry["source_stl_sha256"],"extruding_xy_moves":len(moves)})
        if not key[2]:
            z=parsed["first_deposition_z_mm"];first.append((entry,[m for m in moves if abs(float(m["end"][2])-z)<1e-4],identity))
        if key in detail_cases:details.append(detail_plot(detail_cases[key],moves,gcode,identity))
        print(json.dumps({"part":entry["part"],"support_probe":key[2],"local_deposition_identity_matches":matched}),flush=True)
        del moves
    require(set(baseline["slices"])=={r["slug"] for r in path_records},"Local slice identity record is incomplete")
    sheets=first_layer_sheets(first);model_views=[]
    for variant,assembled in MODEL_VIEWS:
        filename=f"actual-model--{FAMILY}--{variant}"+("--assembled" if assembled else "")+".png"
        path=OUT/filename;record=render(manifests[variant],path,assembled=assembled)
        record["image"]=rel(path);record["scope"]="Actual exported STL triangles and declared poses; no manufactured-part photograph or fresh visual-review claim."
        model_views.append(record)
    write(OUT/"details-receipt.json",{"generation_kind":"REGENERATED_ACTUAL_GCODE_PLOTS","script_sha256":sha(Path(__file__)),"parser_sha256":sha(ROOT/"tools/slice_fabrication3.py"),"plots":details})
    write(OUT/"first-layer-sheets-receipt.json",{"generation_kind":"REGENERATED_COMPLETE_FIRST_LAYERS","sheets":sheets})
    write(OUT/"model-preview-bindings.json",{"generation_kind":"REGENERATED_ACTUAL_STL_VIEWS","renderer_sha256":sha(ROOT/"tools/render_fabrication3.py"),"images":model_views})
    receipt_path=OUT/"specialist-evidence-receipt.json"
    receipt={"status":"GENERATED_IDENTITIES_MATCH_LOCAL_INSPECTION" if not mismatches else "GENERATED_LOCAL_REVIEW_IDENTITIES_DIFFER",
        "new_visual_review_performed":False,"physical_status":"UNPRINTED / Experimental / Draft / HOLD",
        "identity_schema":IDENTITY_SCHEMA,"identity_scope":IDENTITY_SCOPE,"baseline":rel(BASELINE),"baseline_sha256":sha(BASELINE),
        "local_narrative_record":rel(FAMILY_DIR/"qualification-review.json"),"local_narrative_record_sha256":sha(FAMILY_DIR/"qualification-review.json"),
        "source_run":os.environ.get("GITHUB_RUN_ID","local"),"source_commit":os.environ.get("GITHUB_SHA"),
        "script_sha256":sha(Path(__file__)),"parser_sha256":sha(ROOT/"tools/slice_fabrication3.py"),"renderer_sha256":sha(ROOT/"tools/render_fabrication3.py"),
        "current_standard_review_receipt_sha256":sha(REVIEW/"feature-review-receipt.json"),"current_slicing_summary_sha256":sha(SLICING/f"slicing-summary-{FAMILY}.json"),
        "current_profile_sha256":sha(profile),"current_part_identities":current_parts,"current_cad_sources_sha256":sources,
        "slices":path_records,"raw_gcode_hash_differences":raw_differences,"identity_mismatches":mismatches,
        "outputs_sha256":{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p!=receipt_path},
        "scope":"Evidence regeneration and identity comparison only. The narrative inspection belongs to the fixed local record and its explicit inspected scopes. Matching paths do not constitute a new visual review, and changed paths must receive a new inspection before reusing that narrative."}
    write(receipt_path,receipt)
    print(json.dumps({"status":receipt["status"],"actual_slices":len(path_records),"images":len(details)+len(sheets)+len(model_views),"identity_mismatches":mismatches}),flush=True)
    return int(args.require_local_identities and bool(mismatches))

if __name__=="__main__":raise SystemExit(main())
