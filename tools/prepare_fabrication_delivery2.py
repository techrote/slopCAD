#!/usr/bin/env python3
"""Bind every retained model to current sources, geometry receipts and real slices."""
import argparse,csv,hashlib,json,math,os,subprocess,zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FAMILIES=("tool-access-systems","measurement-assembly-fixtures","bench-service-systems")
EVIDENCE=ROOT/"docs/evidence/industrial-fabrication-002/qualification.json"
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,message):
    if not ok: raise ValueError(message)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,default=ROOT/"build/industrial-fabrication-002")
    ap.add_argument("--stage",action="store_true")
    ap.add_argument("--package",action="store_true")
    args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    products=json.loads((ROOT/"docs/industrial-fabrication-collection-002.json").read_text())["products"]
    expected={(p["family"],p["variant"]) for p in products};present=set()
    require(len(products)==len(expected)==12,"Collection II must contain exactly twelve distinct product entries")
    slices=[]
    for p in (args.output/"slicing").glob("slicing-summary-*.json"):
        data=json.loads(p.read_text());require(data["status"]=="SLICED",f"Slicing failed: {p}")
        slices.extend(data["parts"])
    seen_slice_ids=set()
    for item in slices:
        identity=(item["family"],item["variant"],item["part"],item["supports_enabled"])
        require(identity not in seen_slice_ids,"Duplicate delivery slice identity")
        seen_slice_ids.add(identity)
        slug="--".join(identity[:3])+("--support-probe" if identity[3] else "")
        require(digest(args.output/"slicing"/(slug+".gcode"))==item["gcode_sha256"],"Delivered G-code changed")
        require(item["profile_sha256"]==digest(ROOT/"tools/slicer-evaluation-06.ini"),"Delivered slice profile changed")
        if identity[3]:
            require("--support-material" in item["command"] and "--support-material-auto" in item["command"],
                    "Delivered support probe was not enabled")
    rows=[];stage=[];variants=[]
    trials=[];feature_reviews=[]
    for family in FAMILIES:
        family_dir=ROOT/"projects"/family
        require((family_dir/"README.md").is_file(),f"Missing family instructions: {family}")
        declared={p.parent.name for p in family_dir.glob("*/params.json")}
        exported={p.parent.name for p in family_dir.glob("*/exports.json")}
        require(declared==exported,f"Missing or stale default variant exports: {family}")
        for variant_name in declared:
            require((family_dir/variant_name/"README.md").is_file(),f"Missing variant instructions: {family}/{variant_name}")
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
        review=json.loads((args.output/"review"/family/"feature-review-receipt.json").read_text())
        require(review["status"]=="ACTUAL_GCODE_FEATURES_EXTRACTED",f"Missing actual critical-layer evidence: {family}")
        for name,sha in review["sources_sha256"].items():
            require(digest(ROOT/name)==sha,f"Critical-layer review source changed: {name}")
        for name,sha in review["outputs_sha256"].items():
            require(digest(args.output/"review"/family/name)==sha,f"Critical-layer evidence changed: {family}/{name}")
        feature_reviews.append(review)
        for manifest in sorted((ROOT/"projects"/family).glob("*/exports.json")):
            data=json.loads(manifest.read_text());variant=data["variant"];present.add((family,variant))
            require(review["production_exports_sha256"].get(variant)==digest(manifest),
                    f"Critical-layer review uses different production exports: {family}/{variant}")
            for name,sha in data["sources_sha256"].items():
                require(digest(ROOT/name)==sha,f"Source changed: {name}")
            common=manifest.parent/"validation.json";local=manifest.parent/"family-validation.json"
            for path in (common,local):
                check=json.loads(path.read_text())
                require(check["status"]=="PASS",f"Failed receipt {path}")
                require(check["exports_sha256"]==digest(manifest),f"Stale receipt {path}")
            stage.extend([manifest,common,local])
            for part in data["parts"]:
                metadata=part.get("metadata",{})
                quantity=metadata.get("quantity",1)
                require(type(quantity) is int and quantity>0,"Component quantity must be a positive integer")
                poses=metadata.get("assembly_poses")
                if poses is not None:
                    require(isinstance(poses,list) and len(poses)==quantity,"Assembly poses disagree with required quantity")
                    for pose in poses:
                        for key in ("translate_mm","rotate_xyz_deg"):
                            values=pose.get(key,[0,0,0])
                            require(len(values)==3 and all(math.isfinite(float(v)) for v in values),"Invalid assembly pose")
                for field in ("stl","step"):
                    path=manifest.parent/part[field]
                    require(digest(path)==part[field+"_sha256"],f"Changed export {path}");stage.append(path)
                candidates=[s for s in slices if s["family"]==family and s["variant"]==variant and s["part"]==part["name"] and not s["supports_enabled"]]
                require(len(candidates)==1,f"Expected one actual base-profile slice for {family}/{variant}/{part['name']}")
                require(candidates[0]["source_stl_sha256"]==part["stl_sha256"],"Slice is from a different mesh")
                probes=[s for s in slices if s["family"]==family and s["variant"]==variant and s["part"]==part["name"] and s["supports_enabled"]]
                require(len(probes)==1,f"Expected one enabled automatic support probe for {family}/{variant}/{part['name']}")
                require(probes[0]["source_stl_sha256"]==part["stl_sha256"],"Support probe is from a different mesh")
                if probes[0]["support_deposited_path_length_mm"]>1e-6:
                    require(bool(str(metadata.get("support_policy","")).strip()),
                            f"Undocumented generated supports: {family}/{variant}/{part['name']}")
                row={"family":family,"variant":variant,"part":part["name"],
                    "quantity":part.get("metadata",{}).get("quantity",1),
                    "dimensions_mm":part["cad"]["extents_mm"],"solid_volume_mm3":part["cad"]["volume_mm3"],
                    "stl_sha256":part["stl_sha256"],"step_sha256":part["step_sha256"],
                    "slice_profile_filament_g":candidates[0]["slicer_filament_used_g"],
                    "slice_profile_estimated_time":candidates[0]["slicer_estimated_time"],
                    "automatic_support_probe_filament_g":probes[0]["slicer_filament_used_g"],
                    "automatic_support_path_mm":probes[0]["support_deposited_path_length_mm"],
                    "support_policy":metadata.get("support_policy","")}
                rows.append(row)
            section_views=[manifest.parent/(p["name"]+"-sections.svg") for p in data["parts"]]
            for path in section_views:
                require(path.is_file() and path.stat().st_size>100,f"Missing documented section view: {path}")
                stage.append(path)
            variants.append({"family":family,"variant":variant,"exports_sha256":digest(manifest),
                "common_validation_sha256":digest(common),"family_validation_sha256":digest(local),
                "section_views_sha256":{p.name:digest(p) for p in section_views}})
    require(expected<=present,f"Missing products: {expected-present}")
    require(len(slices)==2*len(rows),"Expected exactly one base slice and one support probe per exported part")
    source_head=os.environ.get("GITHUB_SHA") or subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    result={"status":"GEOMETRY_AND_GENERIC_SLICING_PASS","physical_status":"UNPRINTED; fit/strength/stability provisional",
        "disposition":"Experimental / Draft / HOLD","source_commit":source_head,
        "product_count":len(expected),"variant_count":len(variants),"printable_part_count":len(rows),
        "part_count_scope":"Exported component/coupon entries; repeated geometry and quantities are separate",
        "actual_slice_count":len(slices),"automatic_support_probe_count":sum(bool(s["supports_enabled"]) for s in slices),
        "automatic_support_probes_with_paths":sum(s["supports_enabled"] and s["support_deposited_path_length_mm"]>1e-6 for s in slices),
        "parts":rows,"variants":variants,"parameter_trials":trials,"critical_layer_evidence":feature_reviews}
    EVIDENCE.parent.mkdir(parents=True,exist_ok=True);EVIDENCE.write_text(json.dumps(result,indent=2)+"\n");stage.append(EVIDENCE)
    (args.output/"delivery-manifest.json").write_text(json.dumps(result,indent=2)+"\n")
    with (args.output/"parts-inventory.csv").open("w",newline="") as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
    if args.stage:
        subprocess.run(["git","add","--",*[str(p.relative_to(ROOT)) for p in stage]],cwd=ROOT,check=True)
        # Stage only removals/updates among the new families; no historical tree.
        subprocess.run(["git","add","-u","--",*["projects/"+f for f in FAMILIES]],cwd=ROOT,check=True)
    if args.package:
        archive=args.output/"SLOPCAD-industrial-fabrication-002.zip"
        introduction=args.output/"START-HERE.md"
        introduction.write_text(f"""# SLOPCAD - Industrial Fabrication Renaissance II

This second collection contains {len(expected)} substantial workshop products,
{len(variants)} default product/coupon variants and {len(rows)} exported STL/STEP
part entries. These counts do not imply that every component is a distinct
shape. Repeat quantities are recorded in exports.json and the inventory.
All dimensions use millimetres. All models remain Experimental / Draft / HOLD.

The editable CAD is projects/<family>/model.py plus each variant params.json.
The adjacent STL and STEP files are separate, bed-oriented solids. The repository
retains the complete earlier design history; this ZIP contains the three new
families and the evidence needed to inspect, regenerate and slice them.

## Inspect and modify

Open build/industrial-fabrication-002/SLOPCAD-industrial-fabrication-002-catalogue.pdf
or the self-contained HTML catalogue. Read the variant README and measure real
tools, instruments, board edges, hardware, spools, cables and sheets before
changing their explicit assumed envelopes.

Use Python 3.12 from the collection root:
    python -m venv .venv
    .venv/bin/python -m pip install -r requirements-fabrication.txt
    .venv/bin/python tools/fabrication2.py generate --family tool-access-systems --variant socket-post-cassette --output build/regenerated
    .venv/bin/python tools/fabrication2.py validate --family tool-access-systems --variant socket-post-cassette --output build/regenerated

On Windows use .venv\\Scripts\\python.exe. STEP is the interoperable solid export;
the Python/JSON source preserves design intent. Use the complete Git checkout
when running the historical-identity check, since this ZIP does not duplicate
the earlier collections.

## Manufacturing evidence

Every production folder has source/export identities, common and family
qualification receipts and actual exported-mesh sections. The build directories
contain real PrusaSlicer G-code, critical-layer plots, mesh views and parameter
experiments. Generic G-code is analysis-only: reslice the STL for the real
printer. Print the appropriate fit/section coupon first.

Actual assembly poses include explicit rotations and translations. Seated
interference, bearing contact and withdrawal tests do not establish printed
friction, fastener strength, load capacity, creep, wear, electrical insulation
or temperature suitability. Fit and strength require physical tests.

Source branch:
https://github.com/techrote/slopCAD/tree/renaissance/industrial-fabrication-002
""")
        paths=[]
        for family in FAMILIES: paths.extend((ROOT/"projects"/family).rglob("*"))
        paths.extend((ROOT/"tools").rglob("*.py"));paths.extend((ROOT/"tools").glob("*.ini"))
        paths.extend([ROOT/"requirements-fabrication.txt",ROOT/"docs/printing.md",ROOT/"docs/industrial-fabrication-standard.md",ROOT/"docs/industrial-fabrication-002-standard.md",
                      ROOT/"docs/industrial-fabrication-collection-002.json",ROOT/"tests/test_fabrication_validation.py",ROOT/"tests/test_fabrication2_assembly.py",EVIDENCE])
        paths.extend(p for p in args.output.rglob("*") if p.is_file() and p!=archive
                     and p.name!="archive-sha256.txt" and p.suffix not in (".blend",".log"))
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            seen=set()
            for path in paths:
                if not path.is_file() or "__pycache__" in path.parts or path.suffix==".pyc": continue
                name="START-HERE.md" if path==introduction else str(path.relative_to(ROOT))
                if name not in seen: z.write(path,name);seen.add(name)
        (args.output/"archive-sha256.txt").write_text(digest(archive)+"  "+archive.name+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("parts","variants","parameter_trials","critical_layer_evidence")},indent=2))

if __name__=="__main__": main()
