#!/usr/bin/env python3
"""Extract critical actual toolpaths after hash-authenticated base/support slices.

This generates evidence for visual review. It does not certify physical print
quality or turn a bridge-role length into an unsupported-span measurement.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
DRIVERS={
    "workshop-tool-docks":["tool_docks.py","tool_docks_bridges.py"],
    "precision-instrument-nests":["precision.py"],
    "industrial-deskware":["industrial.py"],
}

def digest(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()

def require(ok,message):
    if not ok: raise ValueError(message)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--family",choices=DRIVERS,required=True)
    p.add_argument("--root",type=Path,default=ROOT/"projects")
    p.add_argument("--slicing",type=Path,default=ROOT/"build/industrial-fabrication/slicing")
    p.add_argument("--output",type=Path,default=ROOT/"build/industrial-fabrication/review")
    p.add_argument("--source-run",default=os.environ.get("GITHUB_RUN_ID","local"))
    args=p.parse_args();models=args.root/args.family;out=args.output/args.family
    out.mkdir(parents=True,exist_ok=True)
    summary_path=args.slicing/f"slicing-summary-{args.family}.json"
    summary=json.loads(summary_path.read_text());require(summary["status"]=="SLICED","Actual slices are required")
    manifests={};parts={}
    for manifest in sorted(models.glob("*/exports.json")):
        data=json.loads(manifest.read_text());manifests[data["variant"]]=digest(manifest)
        for part in data["parts"]: parts[(data["variant"],part["name"])]=(manifest.parent/part["stl"],part)
    seen=set()
    for item in summary["parts"]:
        require(item["family"]==args.family,"Unexpected family in slicing summary")
        key=(item["variant"],item["part"]);source,part=parts[key]
        require(digest(source)==item["source_stl_sha256"]==part["stl_sha256"],"Review mesh identity changed")
        slug="--".join((args.family,*key))+("--support-probe" if item["supports_enabled"] else "")
        require(digest(args.slicing/(slug+".gcode"))==item["gcode_sha256"],"Review G-code identity changed")
        require(item["profile_sha256"]==digest(ROOT/"tools/slicer-evaluation-06.ini"),"Review profile changed")
        identity=(*key,item["supports_enabled"]);require(identity not in seen,"Duplicate actual slice")
        seen.add(identity)
    require(seen=={(*key,mode) for key in parts for mode in (False,True)},"Missing base/support-probe slice")
    scripts=[ROOT/"tools/reviews"/name for name in DRIVERS[args.family]]
    for script in scripts:
        subprocess.run([sys.executable,str(script),"--models",str(models),"--slicing",str(args.slicing),
                        "--output",str(out),"--source-run",args.source_run],check=True,cwd=ROOT)
    receipt=out/"feature-review-receipt.json"
    output_files={str(p.relative_to(out)):digest(p) for p in out.rglob("*")
                  if p.is_file() and p!=receipt and p.suffix in (".png",".json",".md")}
    require(bool(output_files),"No critical-feature evidence generated")
    sources=[*scripts,Path(__file__),ROOT/"tools/slice_fabrication.py"]
    result={"status":"ACTUAL_GCODE_FEATURES_EXTRACTED","family":args.family,
            "source_run":args.source_run,"source_commit":os.environ.get("GITHUB_SHA"),
            "slicer_version":summary["slicer_version"],"profile_sha256":summary["profile_sha256"],
            "production_exports_sha256":manifests,"authenticated_actual_slices":len(seen),
            "sources_sha256":{str(s.relative_to(ROOT)):digest(s) for s in sources},
            "outputs_sha256":output_files,
            "scope":"Targeted actual deposited paths for visual review; physical fit, fusion and strength untested"}
    receipt.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("status","family","authenticated_actual_slices")}))

if __name__=="__main__": main()
