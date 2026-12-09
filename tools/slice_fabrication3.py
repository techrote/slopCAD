#!/usr/bin/env python3
"""Run real PrusaSlicer and inspect actual deposited paths.
Analysis G-code has no verified machine startup routine and is not print-ready.
"""
import argparse,hashlib,json,os,re,subprocess
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
PROFILE=ROOT/"tools/slicer-evaluation-06.ini"
FAMILIES=("tool-handling-systems","layout-assist-fixtures","finishing-bench-systems")

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def parse_gcode(path):
    text=path.read_text(errors="strict")
    xyz=np.zeros(3);e=0.;relative_e=False;relative_xyz=False;role="unclassified";width=.66;moves=[]
    for raw in text.splitlines():
        if raw.startswith(";TYPE:"): role=raw.split(":",1)[1].strip()
        if raw.startswith(";WIDTH:"):
            try: width=float(raw.split(":",1)[1])
            except ValueError: pass
        line=raw.split(";",1)[0].strip()
        if not line: continue
        words=line.split();cmd=words[0];vals={}
        for word in words[1:]:
            try: vals[word[0]]=float(word[1:])
            except (ValueError,IndexError): pass
        if cmd=="M82": relative_e=False
        elif cmd=="M83": relative_e=True
        elif cmd=="G90": relative_xyz=False
        elif cmd=="G91": relative_xyz=True
        elif cmd=="G92":
            if "E" in vals: e=vals["E"]
            for k,n in enumerate("XYZ"):
                if n in vals: xyz[k]=vals[n]
        elif cmd in ("G0","G1"):
            nxt=xyz.copy()
            for k,n in enumerate("XYZ"):
                if n in vals: nxt[k]=xyz[k]+vals[n] if relative_xyz else vals[n]
            de=vals.get("E",0) if relative_e else vals.get("E",e)-e
            if "E" in vals: e=e+vals["E"] if relative_e else vals["E"]
            distance=float(np.linalg.norm(nxt[:2]-xyz[:2]))
            if de>1e-7 and distance>1e-6:
                moves.append({"start":xyz.copy(),"end":nxt.copy(),"extrusion_mm":de,
                              "xy_length_mm":distance,"role":role,"width_mm":width})
            xyz=nxt
    if not moves: raise ValueError(f"No extruding XY moves: {path}")
    zs=sorted(set(round(float(m["end"][2]),4) for m in moves))
    roles={}
    for m in moves: roles[m["role"]]=roles.get(m["role"],0.)+m["xy_length_mm"]
    first=[m for m in moves if abs(float(m["end"][2])-zs[0])<1e-4]
    def extract(pattern):
        match=re.search(pattern,text,re.M)
        return match.group(1).strip() if match else None
    result={"status":"SLICED","gcode_sha256":digest(path),"deposited_z_levels":len(zs),
        "first_deposition_z_mm":zs[0],"last_deposition_z_mm":zs[-1],"extruding_xy_moves":len(moves),
        "first_layer_extruding_moves":len(first),
        "first_layer_deposited_path_length_mm":float(sum(m["xy_length_mm"] for m in first)),
        "deposited_path_by_role_mm":roles,
        "support_deposited_path_length_mm":sum(v for k,v in roles.items() if "support" in k.lower()),
        "bridge_deposited_path_length_mm":sum(v for k,v in roles.items() if "bridge" in k.lower()),
        "slicer_filament_used_mm":extract(r"^; filament used \[mm\] = (.+)$"),
        "slicer_filament_used_g":extract(r"^; filament used \[g\] = (.+)$"),
        "slicer_estimated_time":extract(r"^; estimated printing time \(normal mode\) = (.+)$"),
        "interpretation":"Actual generic-profile toolpaths; physical fit/strength unqualified"}
    return result,moves

def draw_layers(path,moves,title):
    zs=sorted(set(round(float(m["end"][2]),4) for m in moves))
    picks=sorted(set([0,min(1,len(zs)-1),min(2,len(zs)-1),len(zs)//2,max(0,len(zs)-2),len(zs)-1]))
    fig,axes=plt.subplots(2,3,figsize=(15,8.5),squeeze=False)
    for ax,idx in zip(axes.flat,picks):
        z=zs[idx];selected=[m for m in moves if abs(float(m["end"][2])-z)<1e-4];groups={}
        for m in selected: groups.setdefault(m["role"],[]).append([m["start"][:2],m["end"][:2]])
        for role,lines in groups.items():
            lower=role.lower()
            color="#bb3a27" if "support" in lower else "#ce881f" if "bridge" in lower else "#126b76" if "external" in lower else "#577f85"
            ax.add_collection(LineCollection(lines,colors=color,linewidths=.45,alpha=.9))
        ax.autoscale();ax.set_aspect("equal");ax.set_title(f"Layer {idx+1}: Z={z:.2f} mm",fontsize=10)
        ax.tick_params(labelsize=7);ax.set_facecolor("#f4f7f8")
    for ax in list(axes.flat)[len(picks):]: ax.axis("off")
    fig.suptitle(title+"\nActual slicer paths: teal exterior, amber bridge, red support",fontsize=12)
    fig.tight_layout(rect=(0,0,1,.93));fig.savefig(path,dpi=130);plt.close(fig)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT/"projects")
    p.add_argument("--output",type=Path,default=ROOT/"build/industrial-fabrication-003/slicing")
    p.add_argument("--slicer",default="prusa-slicer")
    p.add_argument("--family",choices=["all",*FAMILIES],default="all")
    p.add_argument("--variant",default="all")
    p.add_argument("--support-probe",action="store_true")
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,LIBGL_ALWAYS_SOFTWARE="1")
    # PrusaSlicer packages expose their version in --help; --version is not
    # accepted by every packaged CLI. Keep the actual banner as evidence.
    v=subprocess.run([args.slicer,"--help"],capture_output=True,text=True,env=env)
    banner=(v.stdout+v.stderr).strip()
    (args.output/"slicer-help-banner.txt").write_text(banner+"\n")
    if v.returncode:
        raise RuntimeError(f"Slicer --help failed ({v.returncode}): {banner[-3000:]}")
    match=re.search(r"PrusaSlicer[^\r\n]*\d[^\r\n]*",banner)
    if not match:
        raise RuntimeError("Cannot identify actual PrusaSlicer version from --help banner")
    version=match.group(0)
    print("Actual slicer:",version,flush=True)
    rows=[];failures=[]
    families=FAMILIES if args.family=="all" else [args.family]
    for family in families:
        for manifest in sorted((args.root/family).glob("*/exports.json")):
            data=json.loads(manifest.read_text());variant=data["variant"]
            if args.variant!="all" and args.variant!=variant: continue
            if not (manifest.parent/"family-validation.json").exists():
                failures.append({"variant":variant,"error":"No family validation receipt"});continue
            for part in data["parts"]:
                source=manifest.parent/part["stl"]
                if digest(source)!=part["stl_sha256"]: raise ValueError(f"Changed mesh {source}")
                for supports in ([False,True] if args.support_probe else [False]):
                    slug=f'{family}--{variant}--{part["name"]}'+("--support-probe" if supports else "")
                    output=args.output/f"{slug}.gcode"
                    # Fix island ordering across hosts before reusing a reviewed
                    # ordered-deposition identity. The profile remains unchanged.
                    cmd=[args.slicer,"--export-gcode","--load",str(PROFILE),"--center","200,200",
                         "--output",str(output),"--threads","1"]
                    if supports: cmd+=["--support-material","--support-material-auto"]
                    cmd.append(str(source))
                    run=subprocess.run(cmd,capture_output=True,text=True,env=env)
                    (args.output/f"{slug}.log").write_text(run.stdout+"\n"+run.stderr)
                    if run.returncode or not output.exists():
                        failures.append({"part":slug,"returncode":run.returncode,"log":f"{slug}.log"})
                        print("SLICER_FAIL",slug,run.stdout[-2000:],run.stderr[-2000:],flush=True);continue
                    receipt,moves=parse_gcode(output)
                    receipt.update({"family":family,"variant":variant,"part":part["name"],
                        "source_stl_sha256":digest(source),"slicer_version":version,
                        "profile_sha256":digest(PROFILE),"command":cmd,"supports_enabled":supports,
                        "machine_use":"ANALYSIS ONLY"})
                    (args.output/f"{slug}.json").write_text(json.dumps(receipt,indent=2)+"\n")
                    draw_layers(args.output/f"{slug}-layers.png",moves,slug)
                    rows.append(receipt)
                    print(json.dumps({k:receipt[k] for k in ("family","variant","part","status",
                        "slicer_filament_used_g","support_deposited_path_length_mm")}),flush=True)
    summary={"status":"FAIL" if failures or not rows else "SLICED","slicer_version":version,
        "profile_sha256":digest(PROFILE),"parts":rows,"failures":failures,
        "scope":"Actual generic-profile slicing. Images require review; physical qualification is separate."}
    (args.output/f"slicing-summary-{args.family}.json").write_text(json.dumps(summary,indent=2)+"\n")
    return int(bool(failures) or not rows)
if __name__=="__main__": raise SystemExit(main())
