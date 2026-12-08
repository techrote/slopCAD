#!/usr/bin/env python3
"""Verify every pre-existing file, excluding the two additive project indexes."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    data=json.loads((ROOT/"docs/evidence/industrial-fabrication-001/historical-identities.json").read_text())
    failed=[]
    for name,expected in data["preserved_git_blob_sha"].items():
        path=ROOT/name
        if not path.is_file(): failed.append(name);continue
        raw=path.read_bytes()
        actual=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        if actual!=expected: failed.append(name)
    print(json.dumps({"status":"FAIL" if failed else "PASS","base_commit":data["base_commit"],
        "preserved_files":len(data["preserved_git_blob_sha"]),"changed_or_missing":failed},indent=2))
    return int(bool(failed))
if __name__=="__main__": raise SystemExit(main())
