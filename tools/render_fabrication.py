#!/usr/bin/env python3
"""Render actual binary STL triangles with a bounded-memory orthographic z-buffer.
One of each unique printable part is shown. Repeat quantities are in the BOM.
No conceptual or reconstructed geometry is used.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parents[1]
COLORS={"workshop-tool-docks":[(42,103,119),(199,121,53),(98,140,145)],
        "precision-instrument-nests":[(47,111,102),(184,141,66),(110,138,141)],
        "industrial-deskware":[(92,107,119),(184,104,48),(135,151,158)]}
def norm(v):
    v=np.asarray(v,dtype=float);return v/np.linalg.norm(v)
def read_stl(path):
    raw=path.read_bytes();n=int.from_bytes(raw[80:84],"little")
    if len(raw)!=84+50*n: raise ValueError(f"Expected binary STL: {path}")
    dt=np.dtype([("n","<f4",(3,)),("v","<f4",(3,3)),("a","<u2")])
    return np.frombuffer(raw,dtype=dt,count=n,offset=84)["v"].astype(float)
def assembly_translations(data,row):
    """Use recorded, validated assembly poses; never invent tool geometry."""
    family,variant=data["family"],data["variant"];meta=row.get("metadata",{})
    if family=="workshop-tool-docks" and variant=="keyed-bit-cassette":
        dock=next(p for p in data["parts"] if p["name"]=="dock")
        return [[0,0,dock["metadata"]["assembly"]["cassette_seating_z_mm"]]] if row["name"]=="cassette" else [[0,0,0]]
    if family=="precision-instrument-nests" and variant in ("ruler-bridge-300","caliper-sled-150","brass-ruler-caddy"):
        if "assembly_centres_xy_mm" in meta:
            return [[x,y,meta["assembly_z_mm"]] for x,y in meta["assembly_centres_xy_mm"]]
        return [meta.get("assembly_translate_mm",[0,0,0])]
    if family=="industrial-deskware" and variant=="cartridge-station":
        return [meta["assembly"]["translation_mm"]]
    return None

def render(manifest,destination,size=(1500,1000),assembled=False):
    data=json.loads(manifest.read_text());parts=[]
    transforms=[]
    for colour_index,row in enumerate(data["parts"]):
        path=manifest.parent/row["stl"]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=row["stl_sha256"]: raise ValueError("Changed STL")
        t=read_stl(path);lo,hi=t.min(axis=(0,1)),t.max(axis=(0,1))
        poses=assembly_translations(data,row) if assembled else [[0,0,0]]
        if poses is None: raise ValueError("No verified assembly convention for this variant")
        for translation in poses:
            parts.append({"name":row["name"],"t":t.copy()+np.asarray(translation),
                          "lo":lo,"extent":hi-lo,"colour_index":colour_index})
            transforms.append({"part":row["name"],"translation_mm":translation})
    area=sum(p["extent"][0]*p["extent"][1] for p in parts)
    span=max(max(p["extent"][0] for p in parts),np.sqrt(area)*1.5)
    gap=max(8,span*.045);x=y=d=0
    # Put lower components toward the camera so small keys/saddles are not
    # hidden behind a tall tray in the disassembled kit view.
    for p in ([] if assembled else sorted(parts,key=lambda p:float(p["extent"][2]))):
        dx,dy=p["extent"][:2]
        if x and x+dx>span+gap: x=0;y+=d+gap;d=0
        p["t"]+=np.array([x,y,0])-p["lo"];x+=dx+gap;d=max(d,dy)
    triangles=np.concatenate([p["t"] for p in parts])
    facing=norm([1.15,-1.6,1.5]);right=norm(np.cross([0,0,1],facing));up=norm(np.cross(facing,right))
    matrix=np.column_stack([right,up,facing]);projected=triangles@matrix
    lo,hi=projected.min(axis=(0,1)),projected.max(axis=(0,1));centre=(lo+hi)/2
    w,h=size;scale=min(w*.88/(hi[0]-lo[0]),h*.84/(hi[1]-lo[1]))
    def screen(v):
        q=v@matrix;q[...,0]=(q[...,0]-centre[0])*scale+w/2;q[...,1]=h/2-(q[...,1]-centre[1])*scale
        return q
    background=Image.new("RGB",size,(243,247,248));shadow=Image.new("L",size,0);draw=ImageDraw.Draw(shadow)
    light=norm([-.55,-.75,1.7]);shadow_tri=screen(triangles-triangles[:,:,2,None]*light/light[2])
    for t in shadow_tri: draw.polygon([tuple(x) for x in t[:,:2]],fill=42)
    shadow=shadow.filter(ImageFilter.GaussianBlur(max(2,w*.004)))
    background.paste((80,99,106),(0,0,w,h),shadow);pixels=np.array(background)
    zbuf=np.full((h,w),-np.inf,dtype=np.float32);nbuf=np.zeros((h,w,3),dtype=np.float32)
    palette=COLORS[data["family"]];fill=norm([1,.4,.5])
    for k,p in enumerate(parts):
        t=p["t"];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);nn/=np.linalg.norm(nn,axis=1)[:,None]
        for tri,n in zip(screen(t),nn):
            if n@facing<=1e-8: continue
            x0,y0,z0=tri[0];x1,y1,z1=tri[1];x2,y2,z2=tri[2]
            xmin=max(0,int(np.floor(min(x0,x1,x2))));xmax=min(w-1,int(np.ceil(max(x0,x1,x2))))
            ymin=max(0,int(np.floor(min(y0,y1,y2))));ymax=min(h-1,int(np.ceil(max(y0,y1,y2))))
            if xmin>xmax or ymin>ymax: continue
            den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(den)<1e-10: continue
            xx,yy=np.meshgrid(np.arange(xmin,xmax+1)+.5,np.arange(ymin,ymax+1)+.5)
            a=((y1-y2)*(xx-x2)+(x2-x1)*(yy-y2))/den
            b=((y2-y0)*(xx-x2)+(x0-x2)*(yy-y2))/den;c=1-a-b;depth=a*z0+b*z1+c*z2
            view=zbuf[ymin:ymax+1,xmin:xmax+1]
            inside=(a>=-1e-7)&(b>=-1e-7)&(c>=-1e-7)&(depth>view)
            shade=.49+.47*max(0,float(n@light))+.09*max(0,float(n@fill))
            color=np.clip(np.array(palette[p["colour_index"]%len(palette)])*shade+18,0,255).astype(np.uint8)
            view[inside]=depth[inside];pixels[ymin:ymax+1,xmin:xmax+1][inside]=color
            nbuf[ymin:ymax+1,xmin:xmax+1][inside]=n
    valid=np.isfinite(zbuf);edge=np.zeros((h,w),bool)
    for axis in (0,1): edge|=(np.linalg.norm(nbuf-np.roll(nbuf,1,axis=axis),axis=2)>.6)&valid&np.roll(valid,1,axis=axis)
    pixels[edge]=(pixels[edge]*.83).astype(np.uint8)
    Image.fromarray(pixels).save(destination)
    return {"family":data["family"],"variant":data["variant"],"image":destination.name,
        "view":"Actual STL assembly at recorded rigid translations" if assembled else "Actual STL geometry; one of each unique printable part, quantities in BOM",
        "assembly_transforms":transforms if assembled else None,
        "scene_extents_mm":(triangles.max(axis=(0,1))-triangles.min(axis=(0,1))).tolist(),
        "renderer":"Orthographic triangle z-buffer; no reconstructed surfaces",
        "triangles":len(triangles),"image_sha256":hashlib.sha256(destination.read_bytes()).hexdigest(),
        "stl_sha256":{r["stl"]:r["stl_sha256"] for r in data["parts"]}}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT/"projects")
    p.add_argument("--output",type=Path,default=ROOT/"build/industrial-fabrication/previews")
    p.add_argument("--family",default="*");p.add_argument("--variant",default="*")
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    manifests=sorted(a.root.glob(f"{a.family}/{a.variant}/exports.json"))
    if not manifests: raise SystemExit("No exports")
    index_path=a.output/"preview-index.json"
    prev=json.loads(index_path.read_text()) if index_path.exists() else []
    index={(r["family"],r["variant"]):r for r in prev}
    for m in manifests:
        data=json.loads(m.read_text());dest=a.output/f'{data["family"]}--{data["variant"]}.png'
        row=render(m,dest)
        if assembly_translations(data,data["parts"][0]) is not None:
            assembled_dest=a.output/f'{data["family"]}--{data["variant"]}--assembled.png'
            assembly=render(m,assembled_dest,assembled=True)
            row["assembled_image"]=assembly["image"]
            row["assembled_image_sha256"]=assembly["image_sha256"]
            row["assembly_transforms"]=assembly["assembly_transforms"]
            row["assembly_extents_mm"]=assembly["scene_extents_mm"]
        index[(row["family"],row["variant"])]=row
        print("Rendered",row["family"],row["variant"],row["triangles"],flush=True)
    index_path.write_text(json.dumps(list(index.values()),indent=2)+"\n")
if __name__=="__main__": main()
