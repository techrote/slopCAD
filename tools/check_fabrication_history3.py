#!/usr/bin/env python3
"""Protect all earlier blobs/modes and require additive-only catalogue indexes."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def is_subsequence(original,current):
    iterator=iter(current)
    return all(any(candidate==line for candidate in iterator) for line in original)

def main():
    data=json.loads((ROOT/'docs/evidence/industrial-fabrication-003/historical-identities.json').read_text())
    failed=[]
    for name,expected in data['preserved_git_blob_sha'].items():
        p=ROOT/name;mode=data['preserved_git_mode'][name]
        if not p.exists() and not p.is_symlink():failed.append(name+':missing');continue
        if mode=='120000':
            if not p.is_symlink():failed.append(name+':symlink-mode');continue
            raw=os.readlink(p).encode()
        else:
            if not p.is_file() or p.is_symlink():failed.append(name+':file-mode');continue
            executable=bool(p.stat().st_mode&stat.S_IXUSR)
            if executable!=(mode=='100755'):failed.append(name+':executable-mode')
            raw=p.read_bytes()
        actual=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        if actual!=expected:failed.append(name+':content')
    for name,record in data['additive_indexes'].items():
        if not is_subsequence(record['content'].splitlines(keepends=True),
                              (ROOT/name).read_text().splitlines(keepends=True)):
            failed.append(name+':nonadditive-index-change')
    print(json.dumps({'status':'FAIL' if failed else 'PASS','base_commit':data['base_commit'],
        'preserved_files':len(data['preserved_git_blob_sha']),'additive_indexes_checked':len(data['additive_indexes']),
        'changed_or_missing':failed},indent=2))
    return int(bool(failed))
if __name__=='__main__':raise SystemExit(main())
