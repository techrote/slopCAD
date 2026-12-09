#!/usr/bin/env python3
"""Bind every retained model to current sources, geometry receipts and real slices."""
import argparse,csv,hashlib,json,math,os,subprocess,zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FAMILIES=("tool-handling-systems","layout-assist-fixtures","finishing-bench-systems")
EVIDENCE=ROOT/"docs/evidence/industrial-fabrication-003/qualification.json"
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,message):
    if not ok: raise ValueError(message)

def bound_hash(path,expected,label):
    require(path.is_file() and digest(path)==expected,f"Missing or changed {label}: {path}")

def authenticate_catalogue(output,variants):
    """Publication and packaging require the complete current visual deliverable."""
    path=output/"catalogue-receipt.json"
    require(path.is_file(),"Generate the complete current catalogue before publication or packaging")
    data=json.loads(path.read_text())
    require(data["status"]=="PASS" and data["products_present"]==12 and data["missing_products"]==[],
            "An incomplete or draft catalogue cannot accompany a completed collection")
    require(data["variants"]==len(variants),"Catalogue omits current default product/coupon variants")
    bound_hash(ROOT/"docs/industrial-fabrication-collection-003.json",data["configuration_sha256"],"catalogue configuration")
    bound_hash(ROOT/"tools/catalogue_fabrication3.py",data["catalogue_source_sha256"],"catalogue generator")
    expected={f"{v['family']}/{v['variant']}":v["exports_sha256"] for v in variants}
    require(data["exports_sha256"]==expected,"Catalogue uses missing or stale production exports")
    for key,parts in data["preview_source_hashes"].items():
        manifest=json.loads((ROOT/"projects"/key/"exports.json").read_text())
        require(parts==manifest["parts"],f"Catalogue geometry/poses differ: {key}")
    require(set(data["preview_source_hashes"])==set(expected),"Catalogue geometry inventory is incomplete")
    require(bool(data.get("inputs_sha256")),"Catalogue view and slicing inputs are not bound")
    for name,sha in data["inputs_sha256"].items():bound_hash(ROOT/name,sha,"catalogue evidence input")
    required_outputs={"SLOPCAD-industrial-fabrication-003-catalogue.pdf","SLOPCAD-industrial-fabrication-003-catalogue.html","catalogue-cover.png"}
    require(set(data["outputs_sha256"])==required_outputs,"Catalogue output bundle is incomplete")
    for name,sha in data["outputs_sha256"].items():bound_hash(output/name,sha,"catalogue output")
    require(data["pdf_sha256"]==data["outputs_sha256"]["SLOPCAD-industrial-fabrication-003-catalogue.pdf"],"Conflicting PDF identities")

def supplemental_evidence(family,output,slices):
    """Authenticate reproducible specialist evidence without claiming a new review."""
    folder=ROOT/"projects"/family
    review=output/"review"/family
    if family=="tool-handling-systems":
        path=review/"specialist-details/specialist-evidence-receipt.json"
        data=json.loads(path.read_text())
        require(data["status"]=="GENERATED_IDENTITIES_MATCH_LOCAL_INSPECTION", "Tool-handling local inspection identities differ")
        require(data["new_visual_review_performed"] is False and data["identity_mismatches"]==[],
                "Regeneration must preserve the explicit local-only visual inspection scope")
        bindings={
            "baseline_sha256":ROOT/data["baseline"],
            "local_narrative_record_sha256":ROOT/data["local_narrative_record"],
            "script_sha256":folder/"scripts/reproduce_review_evidence.py",
            "parser_sha256":ROOT/"tools/slice_fabrication3.py",
            "renderer_sha256":ROOT/"tools/render_fabrication3.py",
            "current_standard_review_receipt_sha256":review/"feature-review-receipt.json",
            "current_slicing_summary_sha256":output/"slicing"/f"slicing-summary-{family}.json",
            "current_profile_sha256":ROOT/"tools/slicer-evaluation-06.ini"}
        for key,file in bindings.items():bound_hash(file,data[key],key)
        baseline=json.loads(bindings["baseline_sha256"].read_text())
        require(data["identity_schema"]==baseline["identity_schema"],"Deposited-path identity schema differs")
        actual_parts={};actual_sources={}
        for manifest in folder.glob("*/exports.json"):
            exported=json.loads(manifest.read_text());actual_sources.update(exported["sources_sha256"])
            for p in exported["parts"]:
                actual_parts[f"{exported['variant']}/{p['name']}"]={
                    "stl_sha256":p["stl_sha256"],"quantity":p["metadata"]["quantity"],
                    "assembly_poses":p["metadata"]["assembly_poses"],"print_orientation":p["metadata"]["print_orientation"]}
        require(data["current_part_identities"]==baseline["part_identities"]==actual_parts,
                "Supplemental tool-handling geometry, poses or BOM quantities changed")
        require(data["current_cad_sources_sha256"]==baseline["cad_sources_sha256"]==actual_sources,
                "Supplemental tool-handling source identities changed")
        for name,sha in actual_sources.items():bound_hash(ROOT/name,sha,"supplemental CAD source")
        expected={"--".join((s["family"],s["variant"],s["part"]))+("--support-probe" if s["supports_enabled"] else ""):s
                  for s in slices if s["family"]==family}
        require(len(data["slices"])==len(expected)==36 and {s["slug"] for s in data["slices"]}==set(expected),
                "Missing tool-handling deposited-path witnesses")
        for item in data["slices"]:
            slug=item["slug"];old=baseline["slices"][slug];current=expected[slug]
            require(item["matches_local_deposited_path"] is True and item["deposited_path_sha256"]==old["deposited_path_sha256"],
                    f"Unreviewed changed deposited paths: {slug}")
            require(item["gcode_sha256"]==current["gcode_sha256"] and item["source_stl_sha256"]==current["source_stl_sha256"],
                    f"Supplemental path identity refers to stale artifacts: {slug}")
        require(len(data["outputs_sha256"])>=18,"Incomplete regenerated tool-handling evidence")
        for name,sha in data["outputs_sha256"].items():bound_hash(path.parent/name,sha,"supplemental evidence output")
    elif family=="layout-assist-fixtures":
        path=review/"layout-detail-evidence.json";data=json.loads(path.read_text())
        require(data["status"]=="ACTUAL_GEOMETRY_AND_DEPOSITION_DETAILS","Missing layout contact/path details")
        require(data["inputs_sha256"].get(str((folder/"scripts/review_details.py").relative_to(ROOT)))==digest(folder/"scripts/review_details.py"),
                "Layout evidence generator is not bound")
        for name,sha in data["inputs_sha256"].items():bound_hash(ROOT/name,sha,"layout evidence input")
        for name,sha in data["outputs_sha256"].items():bound_hash(review/name,sha,"layout evidence output")
        require(len(data["outputs_sha256"])==2 and len(data["magnified_actual_layers"])==3,"Incomplete layout detail views")
        params=json.loads((folder/"centre-finding-square/params.json").read_text())
        require(abs(data["centre_compression_face_area_mm2"]-params["cap_length"]*params["rule_width"])<.02,
                "Centre cap horizontal compression face is not fully seated")
        for item in data["magnified_actual_layers"]:
            matching=[s for s in slices if s["family"]==family and s["variant"]==item["variant"] and
                      s["part"]==item["part"] and s["supports_enabled"]==item["supports_enabled"]]
            require(len(matching)==1 and matching[0]["gcode_sha256"]==item["gcode_sha256"] and
                    matching[0]["source_stl_sha256"]==item["stl_sha256"],"Stale layout deposition enlargement")
    else:
        path=review/"finishing-review.json";data=json.loads(path.read_text())
        require(data["status"]=="RENDERED_FROM_EXPORTED_GEOMETRY","Missing finishing actual-geometry details")
        bound_hash(folder/"scripts/review.py",data["script_sha256"],"finishing review generator")
        require(bool(data.get("helper_sources_sha256")),"Finishing review helper sources are not bound")
        for name,sha in data["helper_sources_sha256"].items():bound_hash(ROOT/name,sha,"finishing review helper")
        for name,sha in data["source_mesh_sha256"].items():bound_hash(ROOT/name,sha,"finishing review mesh")
        manifest=folder/"indexed-panel-easel/exports.json"
        bound_hash(manifest,data["easel_exports_sha256"],"finishing review easel poses")
        parts=json.loads(manifest.read_text())["parts"]
        params=json.loads((folder/"indexed-panel-easel/params.json").read_text())
        require({r["angle_deg"] for r in data["retained_easel_settings"]}==set(params["angles"]),"Missing retained easel setting")
        for setting in data["retained_easel_settings"]:
            poses={p["name"]:(p["metadata"]["angle_poses"][str(setting["angle_deg"])] if p["name"]=="panel-cradle" else p["metadata"]["assembly_poses"][0]) for p in parts}
            require(setting["poses"]==poses,"Rendered easel setting does not use retained poses")
        require(len(data["images"])==2,"Incomplete finishing development/setting evidence")
        for name,sha in data["images"].items():bound_hash(review/name,sha,"finishing review image")
        material_path=review/"hopper-material-comparison.json"
        bound_hash(material_path,data["material_comparison_json_sha256"],"actual hopper material comparison")
        material=json.loads(material_path.read_text())
        require(material==data["material_comparison"],"Conflicting hopper comparison records")
        require(material["support_probe_enabled_for_every_row"] is True and len(material["rows"])==5,
                "Hopper comparison must retain the same support-probe mode for all five candidates")
        bound_hash(ROOT/"tools/slicer-evaluation-06.ini",material["profile_sha256"],"hopper comparison profile")
        for row in material["rows"]:
            bindings=row.get("tracked_inputs_sha256",row.get("current_inputs_sha256",{}))
            require(bool(bindings),"Missing hopper comparison input identities")
            for name,sha in bindings.items():bound_hash(ROOT/name,sha,"hopper comparison input")
        current=[s for s in slices if s["family"]==family and s["variant"]=="gated-parts-hopper" and
                 s["part"]=="hopper-body" and s["supports_enabled"]]
        require(len(current)==1,"Missing retained hopper comparison slice")
        last=material["rows"][-1];current=current[0]
        require(last["recorded_gcode_sha256"]==current["gcode_sha256"] and
                abs(last["filament_g"]-float(current["slicer_filament_used_g"]))<1e-6 and
                abs(last["support_path_mm"]-current["support_deposited_path_length_mm"])<1e-6,
                "Hopper material comparison is not from the retained actual slice")
    return {"family":family,"receipt":str(path.relative_to(ROOT)),"receipt_sha256":digest(path),
            "status":data["status"],"scope":"Authenticated evidence regeneration; physical qualification remains provisional."}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,default=ROOT/"build/industrial-fabrication-003")
    ap.add_argument("--stage",action="store_true")
    ap.add_argument("--package",action="store_true")
    ap.add_argument("--check-only",action="store_true",help="Verify current artifacts without assigning a source commit or writing delivery receipts")
    args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    require(not args.check_only or not (args.stage or args.package),"--check-only cannot stage or package files")
    products=json.loads((ROOT/"docs/industrial-fabrication-collection-003.json").read_text())["products"]
    expected={(p["family"],p["variant"]) for p in products};present=set()
    require(len(products)==len(expected)==12,"Collection III must contain exactly twelve distinct product entries")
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
    trials=[];feature_reviews=[];specialist_reviews=[]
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
        specialist_reviews.append(supplemental_evidence(family,args.output,slices))
    require(expected<=present,f"Missing products: {expected-present}")
    require(len(slices)==2*len(rows),"Expected exactly one base slice and one support probe per exported part")
    if args.stage or args.package:authenticate_catalogue(args.output,variants)
    if args.check_only:
        print(json.dumps({"status":"CURRENT_ARTIFACT_IDENTITIES_PASS","products":len(expected),
            "variants":len(variants),"export_entries":len(rows),"actual_slices":len(slices),
            "scope":"Local artifact verification only; no generating source commit assigned and no delivery receipts written."},indent=2))
        return
    source_head=os.environ.get("GITHUB_SHA") or subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    result={"status":"GEOMETRY_AND_GENERIC_SLICING_PASS","physical_status":"UNPRINTED; fit/strength/stability provisional",
        "disposition":"Experimental / Draft / HOLD","source_commit":source_head,
        "product_count":len(expected),"variant_count":len(variants),"printable_part_count":len(rows),
        "part_count_scope":"Exported component/coupon entries; repeated geometry and quantities are separate",
        "actual_slice_count":len(slices),"automatic_support_probe_count":sum(bool(s["supports_enabled"]) for s in slices),
        "automatic_support_probes_with_paths":sum(s["supports_enabled"] and s["support_deposited_path_length_mm"]>1e-6 for s in slices),
        "parts":rows,"variants":variants,"parameter_trials":trials,"critical_layer_evidence":feature_reviews,
        "specialist_evidence":specialist_reviews}
    EVIDENCE.parent.mkdir(parents=True,exist_ok=True);EVIDENCE.write_text(json.dumps(result,indent=2)+"\n");stage.append(EVIDENCE)
    (args.output/"delivery-manifest.json").write_text(json.dumps(result,indent=2)+"\n")
    with (args.output/"parts-inventory.csv").open("w",newline="") as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]));out.writeheader()
        out.writerows({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in row.items()} for row in rows)
    if args.stage:
        subprocess.run(["git","add","--",*[str(p.relative_to(ROOT)) for p in stage]],cwd=ROOT,check=True)
        # Stage only removals/updates among the new families; no historical tree.
        subprocess.run(["git","add","-u","--",*["projects/"+f for f in FAMILIES]],cwd=ROOT,check=True)
    if args.package:
        archive=args.output/"SLOPCAD-industrial-fabrication-003.zip"
        introduction=args.output/"START-HERE.md"
        introduction.write_text(f"""# SLOPCAD - Industrial Fabrication Renaissance III

This third collection contains {len(expected)} substantial workshop products,
{len(variants)} default product/coupon variants and {len(rows)} exported STL/STEP
part entries. These counts do not imply that every component is a distinct
shape. Repeat quantities are recorded in exports.json and the inventory.
All dimensions use millimetres. All models remain Experimental / Draft / HOLD.

The editable CAD is projects/<family>/model.py plus each variant params.json.
The adjacent STL and STEP files are separate, bed-oriented solids. The repository
retains the complete earlier design history; this ZIP contains the three new
families and the evidence needed to inspect, regenerate and slice them.

## Inspect and modify

Open build/industrial-fabrication-003/SLOPCAD-industrial-fabrication-003-catalogue.pdf
or the self-contained HTML catalogue. Read the variant README and measure real
tools, instruments, stock, hardware, panels and abrasive strips before
changing their explicit assumed envelopes.

Use Python 3.12 from the collection root:
    python -m venv .venv
    .venv/bin/python -m pip install -r requirements-fabrication3.txt
    .venv/bin/python tools/fabrication3.py generate --family tool-handling-systems --variant graduated-spanner-gallery --output build/regenerated
    .venv/bin/python tools/fabrication3.py validate --family tool-handling-systems --variant graduated-spanner-gallery --output build/regenerated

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
https://github.com/techrote/slopCAD/tree/renaissance/industrial-fabrication-003
""")
        paths=[]
        for family in FAMILIES: paths.extend((ROOT/"projects"/family).rglob("*"))
        paths.extend((ROOT/"tools").rglob("*.py"));paths.extend((ROOT/"tools").glob("*.ini"))
        paths.extend([ROOT/"AGENTS.md",ROOT/"requirements-fabrication.txt",ROOT/"requirements-fabrication3.txt",ROOT/"docs/printing.md",ROOT/"docs/industrial-fabrication-standard.md",ROOT/"docs/industrial-fabrication-003-standard.md",
                      ROOT/"docs/industrial-fabrication-collection-003.json",ROOT/"tests/test_fabrication_validation.py",
                      ROOT/"tests/test_fabrication2_assembly.py",ROOT/"tests/test_fabrication3_contact.py",EVIDENCE])
        paths.extend((ROOT/"docs/evidence/industrial-fabrication-003").glob("*.json"))
        paths.extend((ROOT/"docs/evidence/industrial-fabrication-003").glob("*.md"))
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
