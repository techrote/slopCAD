#!/usr/bin/env python3
"""Fetch the exact upstream Linux slicer used for Collection III path review.

The SHA-256 is the locally observed identity of the official release archive,
not an upstream signed checksum. Extraction occurs only after it matches.
"""
import argparse
import hashlib
import json
import subprocess
import tarfile
import urllib.request
from pathlib import Path

URL="https://github.com/prusa3d/PrusaSlicer/releases/download/version_2.7.2/PrusaSlicer-2.7.2%2Blinux-x64-GTK3-202402291307.tar.bz2"
SHA256="2c2a1f5addad12e24820d5680ee68b3e99a5618c74badc545e0a8504ea8e8bfc"
TOP="PrusaSlicer-2.7.2+linux-x64-GTK3-202402291307"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory",type=Path,default=Path("build/toolchain/prusaslicer-2.7.2"))
    args=parser.parse_args();directory=args.directory.resolve();directory.mkdir(parents=True,exist_ok=True)
    archive=directory/(TOP+".tar.bz2")
    if not archive.exists():
        temporary=archive.with_suffix(archive.suffix+".partial")
        request=urllib.request.Request(URL,headers={"User-Agent":"SLOPCAD-qualification/003"})
        with urllib.request.urlopen(request,timeout=120) as response,temporary.open("wb") as out:
            while chunk:=response.read(1024*1024):out.write(chunk)
        temporary.replace(archive)
    with archive.open("rb") as stream:actual=hashlib.file_digest(stream,"sha256").hexdigest()
    if actual!=SHA256:raise ValueError("Upstream slicer archive differs from the locally reviewed binary distribution")
    with tarfile.open(archive,"r:bz2") as package:
        if not (directory/TOP).exists():package.extractall(directory,filter="data")
        else:
            # Never overwrite a slicer that another qualification job may be
            # executing. Reuse an existing install only after every archived
            # file/symlink is independently matched to the verified archive.
            for member in package:
                target=directory/member.name
                if member.isfile():
                    if not target.is_file():raise ValueError(f"Incomplete existing slicer installation: {member.name}")
                    with target.open("rb") as current,package.extractfile(member) as expected:
                        if hashlib.file_digest(current,"sha256").digest()!=hashlib.file_digest(expected,"sha256").digest():
                            raise ValueError(f"Changed existing slicer file; choose a fresh directory: {member.name}")
                elif member.issym():
                    if not target.is_symlink() or str(target.readlink())!=member.linkname:
                        raise ValueError(f"Changed existing slicer symlink: {member.name}")
    binary=directory/TOP/"prusa-slicer"
    result=subprocess.run([str(binary),"--help"],capture_output=True,text=True)
    if result.returncode:
        raise RuntimeError(f"Pinned slicer startup failed ({result.returncode}).\n{result.stderr.strip()}\n{result.stdout.strip()}")
    if "PrusaSlicer-2.7.2" not in result.stdout and "PrusaSlicer 2.7.2" not in result.stdout:
        raise ValueError("Extracted slicer did not report the expected version")
    (directory/"download-receipt.json").write_text(json.dumps({
        "source_url":URL,"archive_sha256":actual,"archive_bytes":archive.stat().st_size,
        "identity_scope":"Locally observed official-release archive hash; not a signed upstream checksum",
        "binary":str(binary),"help_first_line":result.stdout.splitlines()[0]},indent=2)+"\n")
    print(binary)

if __name__=="__main__":main()
