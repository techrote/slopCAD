#!/usr/bin/env python3
"""Bind every retained model to current sources, geometry receipts and real slices."""
import argparse,csv,hashlib,json,os,subprocess,zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FAMILIES=("workshop-tool-docks","precision-instrument-nests","industrial-deskware")
EVIDENCE=ROOT/"docs/evidence/industrial-fabrication-001/qualification.json"
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,message):
    if not ok: raise ValueError(message)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,default=ROOT/"build/industrial-fabrication")
    ap.add_argument("--stage",action="store_true")
    ap.add_argument("--package",action="store_true")
    args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    products=json.loads((ROOT/"docs/industrial-fabrication-collection.json").read_text())["products"]
    expected={(p["family"],p["variant"]) for p in products};present=set()
    slices=[]
    for p in (args.output/"slicing").glob("slicing-summary-*.json"):
        data=json.loads(p.read_text());require(data["status"]=="SLICED",f"Slicing failed: {p}")
        slices.extend(data["parts"])
    rows=[];stage=[];variants=[]
    trials=[]
    for family in FAMILIES:
        trial_path=args.output/"parameter-trials"/f"{family}.json"
        trial=json.loads(trial_path.read_text())
        require(trial["status"]=="PASS",f"Parameter trials failed: {family}")
        require(trial["definitions_sha256"]==digest(ROOT/"projects"/family/"parameter-trials.json"),
                f"Parameter definitions changed: {family}")
        definitions=json.loads((ROOT/"projects"/family/"parameter-trials.json").read_text())
        require({r["id"] for r in trial["cases"]}=={r["id"] for r in definitions["cases"]},
                f"Incomplete parameter witnesses: {family}")
        require(bool(trial.get("sources_sha256")),f"Missing parameter witness source binding: {family}")
        for name,sha in trial["sources_sha256"].items():
            require(digest(ROOT/name)==sha,f"Parameter witness source changed: {name}")
        trials.append(trial)
        for manifest in sorted((ROOT/"projects"/family).glob("*/exports.json")):
            data=json.loads(manifest.read_text());variant=data["variant"];present.add((family,variant))
            for name,sha in data["sources_sha256"].items():
                require(digest(ROOT/name)==sha,f"Source changed: {name}")
            common=manifest.parent/"validation.json";local=manifest.parent/"family-validation.json"
            for path in (common,local):
                check=json.loads(path.read_text())
                require(check["status"]=="PASS",f"Failed receipt {path}")
                require(check["exports_sha256"]==digest(manifest),f"Stale receipt {path}")
            stage.extend([manifest,common,local])
            for part in data["parts"]:
                for field in ("stl","step"):
                    path=manifest.parent/part[field]
                    require(digest(path)==part[field+"_sha256"],f"Changed export {path}");stage.append(path)
                candidates=[s for s in slices if s["family"]==family and s["variant"]==variant and s["part"]==part["name"] and not s["supports_enabled"]]
                require(len(candidates)==1,f"Expected one actual base-profile slice for {family}/{variant}/{part['name']}")
                require(candidates[0]["source_stl_sha256"]==part["stl_sha256"],"Slice is from a different mesh")
                row={"family":family,"variant":variant,"part":part["name"],
                    "quantity":part.get("metadata",{}).get("quantity",1),
                    "dimensions_mm":part["cad"]["extents_mm"],"solid_volume_mm3":part["cad"]["volume_mm3"],
                    "stl_sha256":part["stl_sha256"],"step_sha256":part["step_sha256"],
                    "slice_profile_filament_g":candidates[0]["slicer_filament_used_g"],
                    "slice_profile_estimated_time":candidates[0]["slicer_estimated_time"]}
                rows.append(row)
            variants.append({"family":family,"variant":variant,"exports_sha256":digest(manifest),
                "common_validation_sha256":digest(common),"family_validation_sha256":digest(local)})
    require(expected<=present,f"Missing products: {expected-present}")
    source_head=os.environ.get("GITHUB_SHA") or subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    result={"status":"GEOMETRY_AND_GENERIC_SLICING_PASS","physical_status":"UNPRINTED; fit/strength/stability provisional",
        "disposition":"Experimental / Draft / HOLD","source_commit":source_head,
        "product_count":len(expected),"variant_count":len(variants),"printable_part_count":len(rows),
        "parts":rows,"variants":variants,"parameter_trials":trials}
    EVIDENCE.parent.mkdir(parents=True,exist_ok=True);EVIDENCE.write_text(json.dumps(result,indent=2)+"\n");stage.append(EVIDENCE)
    (args.output/"delivery-manifest.json").write_text(json.dumps(result,indent=2)+"\n")
    with (args.output/"parts-inventory.csv").open("w",newline="") as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
    if args.stage:
        subprocess.run(["git","add","--",*[str(p.relative_to(ROOT)) for p in stage]],cwd=ROOT,check=True)
        # Stage only removals/updates among the new families; no historical tree.
        subprocess.run(["git","add","-u","--",*["projects/"+f for f in FAMILIES]],cwd=ROOT,check=True)
    if args.package:
        archive=args.output/"SLOPCAD-industrial-fabrication-001.zip"
        paths=[]
        for family in FAMILIES: paths.extend((ROOT/"projects"/family).rglob("*"))
        paths.extend((ROOT/"tools").glob("*.py"));paths.extend((ROOT/"tools").glob("*.ini"))
        paths.extend([ROOT/"requirements-fabrication.txt",ROOT/"docs/printing.md",ROOT/"docs/industrial-fabrication-standard.md",EVIDENCE])
        paths.extend(p for p in args.output.rglob("*") if p.is_file() and p!=archive
                     and p.name!="archive-sha256.txt" and p.suffix not in (".blend",".log"))
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            seen=set()
            for path in paths:
                if not path.is_file() or "__pycache__" in path.parts or path.suffix==".pyc": continue
                name=str(path.relative_to(ROOT))
                if name not in seen: z.write(path,name);seen.add(name)
        (args.output/"archive-sha256.txt").write_text(digest(archive)+"  "+archive.name+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("parts","variants","parameter_trials")},indent=2))

if __name__=="__main__": main()
