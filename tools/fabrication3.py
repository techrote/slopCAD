#!/usr/bin/env python3
"""Generate and independently validate the third workshop collection."""
from __future__ import annotations
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from fablib import export_parts,require,validate_exports,write_json,sha256

ROOT=Path(__file__).resolve().parents[1]
FAMILIES=("tool-handling-systems","layout-assist-fixtures","finishing-bench-systems")

def load_family(family):
    path=ROOT/"projects"/family/"model.py"
    require(path.is_file(),f"Family source missing: {path}")
    spec=importlib.util.spec_from_file_location(family.replace("-","_"),path)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
    spec.loader.exec_module(module)
    return module

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["generate","validate","list"])
    p.add_argument("--family",choices=["all",*FAMILIES],default="all")
    p.add_argument("--variant",default="all")
    p.add_argument("--output",type=Path)
    p.add_argument("--skip-step-roundtrip",action="store_true",help="Debug only")
    args=p.parse_args()
    families=FAMILIES if args.family=="all" else [args.family]
    summaries=[];failures=[]
    for family in families:
        module=load_family(family);variants=list(module.VARIANTS)
        if args.variant!="all":
            require(args.variant in variants,f"Unknown variant {args.variant}")
            variants=[args.variant]
        for variant in variants:
            if args.action=="list":
                print(f"{family}/{variant}");continue
            src=ROOT/"projects"/family;variant_dir=src/variant
            out=args.output/family/variant if args.output else variant_dir
            try:
                params=json.loads((variant_dir/"params.json").read_text())
                if args.action=="generate":
                    out.mkdir(parents=True,exist_ok=True)
                    # These are new, reproducible experiment outputs, never
                    # historical projects. Remove stale success receipts and
                    # obsolete part files before starting a new generation.
                    for old in out.iterdir():
                        if old.suffix.lower() in (".stl",".step") or old.name in (
                                "exports.json","validation.json","family-validation.json"):
                            old.unlink()
                    parts=module.build(variant,params)
                    sources=[*sorted(src.glob("*.py")),variant_dir/"params.json",
                             ROOT/"tools/fablib.py",ROOT/"tools/fab2lib.py",ROOT/"tools/fab3lib.py",ROOT/"tools/fabrication3.py",
                             ROOT/"requirements-fabrication.txt",ROOT/"requirements-fabrication3.txt"]
                    export_parts(out,parts,sources,family,variant,params)
                    del parts
                common=validate_exports(out,not args.skip_step_roundtrip)
                require(hasattr(module,"validate_exports"),"Family exported-geometry check is required")
                result=module.validate_exports(variant,params,out)
                require(result.get("status")=="PASS","Family checks failed")
                result["exports_sha256"]=sha256(out/"exports.json")
                result["sources_sha256"]=common["sources_sha256"]
                write_json(out/"family-validation.json",result)
                summaries.append({"family":family,"variant":variant,"parts":len(common["parts"]),
                                  "common_geometry":"PASS","family_geometry":"PASS"})
                print(json.dumps(summaries[-1]),flush=True)
            except Exception as exc:
                import traceback
                failures.append({"family":family,"variant":variant,"error":str(exc)})
                print(json.dumps({"status":"FAIL",**failures[-1]}),file=sys.stderr,flush=True)
                traceback.print_exc()
    if args.action!="list":
        output=args.output or ROOT/"build/industrial-fabrication-003"
        write_json(output/f"summary-{args.family}-{args.variant}.json",
                   {"status":"FAIL" if failures else "PASS","variants":summaries,"failures":failures})
    return int(bool(failures))

if __name__=="__main__":
    raise SystemExit(main())
