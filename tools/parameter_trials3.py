#!/usr/bin/env python3
"""Qualify named parameter changes and intended unsafe-setting rejections.

Trials are engineering witnesses, not additional catalogue products. They never
modify a production params.json. A rejection only passes if a ValueError
matches the explicitly expected guard/measurement failure.
"""
from __future__ import annotations
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import argparse
import json
from pathlib import Path
import re
import shutil
import traceback
from fabrication3 import FAMILIES,ROOT,load_family
from fablib import export_parts,validate_exports,write_json,sha256,require


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--family",choices=FAMILIES,required=True)
    ap.add_argument("--case",default="all")
    ap.add_argument("--output",type=Path,default=ROOT/"build/industrial-fabrication-003/parameter-trials")
    args=ap.parse_args();source=ROOT/"projects"/args.family
    definitions=source/"parameter-trials.json"
    config=json.loads(definitions.read_text());module=load_family(args.family)
    require(config["family"]==args.family,"Trial family identity mismatch")
    cases=[c for c in config["cases"] if args.case=="all" or c["id"]==args.case]
    require(bool(cases),"No matching parameter trial")
    input_paths=[*sorted(source.glob("*.py")),definitions,ROOT/"tools/fablib.py",
                 ROOT/"tools/fab2lib.py",ROOT/"tools/fab3lib.py",ROOT/"tools/fabrication3.py",Path(__file__),
                 ROOT/"requirements-fabrication.txt",ROOT/"requirements-fabrication3.txt"]
    input_paths.extend(source/c["variant"]/"params.json" for c in cases)
    source_hashes={str(p.resolve().relative_to(ROOT)):sha256(p) for p in input_paths}
    results=[]
    for case in cases:
        require(re.fullmatch(r"[a-z0-9][a-z0-9-]*",case["id"]),"Unsafe trial id")
        variant=case["variant"];require(variant in module.VARIANTS,"Unknown trial variant")
        require(case["expect"] in ("pass","reject"),"Trial must pass or reject")
        if case["expect"]=="reject": require(bool(case.get("error_contains")),"Rejection must identify the expected guard")
        params_path=source/variant/"params.json"
        params=json.loads(params_path.read_text());params.update(case["overrides"])
        out=args.output/args.family/case["id"]
        if out.exists(): shutil.rmtree(out)
        out.mkdir(parents=True,exist_ok=True)
        used=out/"params-used.json";write_json(used,params)
        sources=[*sorted(source.glob("*.py")),params_path,definitions,used,
                 ROOT/"tools/fablib.py",ROOT/"tools/fab2lib.py",ROOT/"tools/fab3lib.py",ROOT/"tools/fabrication3.py",Path(__file__),
                 ROOT/"requirements-fabrication.txt",ROOT/"requirements-fabrication3.txt"]
        row={"id":case["id"],"variant":variant,"expect":case["expect"],"purpose":case["purpose"],
             "overrides":case["overrides"],"params_sha256":sha256(used)}
        try:
            parts=module.build(variant,params)
            export_parts(out,parts,sources,args.family,variant,params);del parts
            common=validate_exports(out)
            family=module.validate_exports(variant,params,out)
            require(family.get("status")=="PASS","Family validation did not pass")
            family["exports_sha256"]=sha256(out/"exports.json")
            write_json(out/"family-validation.json",family)
            if case["expect"]=="reject":
                row.update(status="FAIL",error="Unsafe-setting witness unexpectedly passed")
            else:
                row.update(status="PASS",parts=len(common["parts"]),
                    common_validation_sha256=sha256(out/"validation.json"),
                    family_validation_sha256=sha256(out/"family-validation.json"))
        except ValueError as exc:
            if case["expect"]=="reject" and case["error_contains"] in str(exc):
                row.update(status="PASS_EXPECTED_REJECTION",observed_rejection=str(exc))
            else:
                row.update(status="FAIL",error=str(exc));traceback.print_exc()
        except Exception as exc:
            row.update(status="FAIL",error=repr(exc));traceback.print_exc()
        results.append(row);print(json.dumps(row),flush=True)
    sources_unchanged=all(sha256(ROOT/name)==digest for name,digest in source_hashes.items())
    result={"status":"PASS" if sources_unchanged and all(r["status"].startswith("PASS") for r in results) else "FAIL",
        "family":args.family,"scope":"Named parameter witnesses only; not arbitrary parameter-space certification",
        "sources_sha256":source_hashes,"sources_unchanged_during_run":sources_unchanged,
        "definitions_sha256":sha256(definitions),"cases":results}
    suffix="" if args.case=="all" else "--"+args.case
    write_json(args.output/f"{args.family}{suffix}.json",result)
    return 0 if result["status"]=="PASS" else 1


if __name__=="__main__": raise SystemExit(main())
