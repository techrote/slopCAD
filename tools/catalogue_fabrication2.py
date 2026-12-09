#!/usr/bin/env python3
"""Build a geometry-derived PDF/HTML catalogue and critical-section appendix.

The release mode refuses missing products, changed preview mesh hashes or
missing validation. --allow-unqualified is only for visibly marked drafts.
"""
from __future__ import annotations
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image as PILImage, ImageDraw
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4,landscape
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
import trimesh

ROOT=Path(__file__).resolve().parents[1]
COLLECTION=ROOT/"docs/industrial-fabrication-collection-002.json"
INK=colors.HexColor("#173039");TEAL=colors.HexColor("#1d727d")
MUTED=colors.HexColor("#52666d");PALE=colors.HexColor("#eef4f5")


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def paragraph(c,text,x,y,width,size=10,color=MUTED,leading=None):
    style=ParagraphStyle("body",fontName="Helvetica",fontSize=size,
                         leading=leading or size*1.35,textColor=color)
    p=Paragraph(html.escape(str(text)),style)
    _,height=p.wrap(width,1000);p.drawOn(c,x,y-height)
    return y-height


def section_image(source,destination):
    mesh=trimesh.load_mesh(source,process=True)
    zmax=float(mesh.bounds[1,2])
    levels=[min(.12,zmax*.1),zmax*.25,zmax*.5,zmax-.12]
    fig,axes=plt.subplots(2,2,figsize=(10,7))
    for ax,z in zip(axes.flat,levels):
        section=mesh.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
        if section:
            for loop in section.discrete: ax.plot(loop[:,0],loop[:,1],color="#176d79",linewidth=.8)
        ax.set_aspect("equal");ax.set_title(f"Z = {z:.3f} mm",fontsize=10)
        ax.tick_params(labelsize=7);ax.set_facecolor("#f3f7f8")
        ax.set_xlabel("X / mm",fontsize=8);ax.set_ylabel("Y / mm",fontsize=8)
    fig.suptitle(source.stem+" / actual STL section contours",fontsize=12)
    fig.tight_layout(rect=(0,0,1,.96));fig.savefig(destination,dpi=130);plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT/"projects")
    p.add_argument("--output",type=Path,default=ROOT/"build/industrial-fabrication-002")
    p.add_argument("--allow-unqualified",action="store_true")
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    config=json.loads(COLLECTION.read_text());previews=args.output/"previews"
    image_rows=json.loads((previews/"preview-index.json").read_text())
    images={(r["family"],r["variant"]):r for r in image_rows}
    products={(r["family"],r["variant"]):r for r in config["products"]}
    collection_families={r["family"] for r in config["products"]}
    records=[];slice_rows=[]
    for sp in (args.output/"slicing").glob("slicing-summary-*.json"):
        slice_rows.extend(json.loads(sp.read_text()).get("parts",[]))
    for manifest in sorted(args.root.glob("*/*/exports.json")):
        data=json.loads(manifest.read_text());key=(data["family"],data["variant"])
        if data["family"] not in collection_families: continue
        if key not in images: raise ValueError(f"No preview for {key}")
        image_row=images[key]
        if image_row["stl_sha256"]!={r["stl"]:r["stl_sha256"] for r in data["parts"]}:
            raise ValueError(f"Stale preview for {key}")
        if digest(previews/image_row["image"])!=image_row["image_sha256"]:
            raise ValueError(f"Changed preview image for {key}")
        assembly=previews/image_row["assembled_image"] if image_row.get("assembled_image") else None
        if assembly and digest(assembly)!=image_row["assembled_image_sha256"]:
            raise ValueError(f"Changed assembly image for {key}")
        common_path=manifest.parent/"validation.json";family_path=manifest.parent/"family-validation.json"
        common=json.loads(common_path.read_text()) if common_path.exists() else {}
        family=json.loads(family_path.read_text()) if family_path.exists() else {}
        qualified=common.get("status")==family.get("status")=="PASS"
        if not qualified and not args.allow_unqualified: raise ValueError(f"Unqualified export {key}")
        product=products.get(key,{"title":data["variant"].replace("-"," ").title(),
                    "purpose":"Supplementary manufacturing coupon or clean-surface alternative. See its project instructions."})
        for row in data["parts"]:
            if digest(manifest.parent/row["stl"])!=row["stl_sha256"]: raise ValueError("Mesh changed")
        matching=[s for s in slice_rows if (s["family"],s["variant"])==key]
        records.append({"key":key,"product":product,"manifest":data,"directory":manifest.parent,
                        "preview":previews/image_row["image"],"qualified":qualified,"slices":matching,
                        "assembly_preview":assembly,"assembly_extents_mm":image_row.get("assembly_extents_mm"),
                        "is_product":key in products})
    present={r["key"] for r in records}
    missing=set(products)-present
    if missing and not args.allow_unqualified: raise ValueError(f"Missing products: {sorted(missing)}")
    order={key:i for i,key in enumerate(products)}
    records.sort(key=lambda r:(not r["is_product"],order.get(r["key"],999),r["key"]))
    sections=args.output/"sections";sections.mkdir(exist_ok=True)
    for r in records:
        for part in r["manifest"]["parts"]:
            dest=sections/f'{r["key"][0]}--{r["key"][1]}--{part["name"]}.png'
            section_image(r["directory"]/part["stl"],dest)
    pdf=args.output/"SLOPCAD-industrial-fabrication-002-catalogue.pdf"
    c=canvas.Canvas(str(pdf),pagesize=A4);W,H=A4
    c.setTitle(config["title"]);c.setAuthor("slopCAD / techrote")
    def footer(page):
        c.setStrokeColor(PALE);c.line(42,45,W-42,45)
        c.setFillColor(MUTED);c.setFont("Helvetica",8)
        c.drawString(42,30,"Actual CAD geometry / millimetres / unprinted / Draft-HOLD")
        c.drawRightString(W-42,30,str(page))
    c.setFillColor(INK);c.rect(0,H-176,W,176,fill=1,stroke=0)
    c.setFillColor(colors.white);c.setFont("Helvetica-Bold",31);c.drawString(42,H-65,"SLOPCAD")
    c.setFont("Helvetica",20);c.drawString(42,H-98,"Industrial Fabrication Renaissance II")
    c.setFont("Helvetica",10);c.drawString(42,H-125,"Twelve practical products / three coherent families / editable solid models")
    c.drawString(42,H-145,"Experimental / Draft / HOLD - physical fit and strength remain provisional")
    grid=[r for r in records if r["is_product"]]
    top=H-195;cw=(W-96)/3;ch=128
    for i,r in enumerate(grid):
        col,row=i%3,i//3;x=42+col*(cw+6);y=top-row*ch
        c.drawImage(ImageReader(str(r["assembly_preview"] or r["preview"])),x,y-94,width=cw,height=94,preserveAspectRatio=True,anchor="c")
        paragraph(c,r["product"]["title"],x,y-98,cw,size=8.5,color=INK)
    paragraph(c,"Each image is rendered from the delivered STL triangles, assembled at recorded poses where applicable. Product pages show separate printable parts and repeat quantities. Views use independent scales. Fit and section coupons follow the twelve products.",42,115,W-84,size=9)
    footer(1);c.showPage()
    for page,r in enumerate(records,2):
        data=r["manifest"];product=r["product"];family,variant=r["key"]
        c.setFillColor(TEAL);c.setFont("Helvetica",9);c.drawString(42,H-42,family.upper().replace("-"," "))
        title_size=22
        while c.stringWidth(product["title"],"Helvetica-Bold",title_size)>W-84: title_size-=.5
        c.setFillColor(INK);c.setFont("Helvetica-Bold",title_size);c.drawString(42,H-73,product["title"])
        paragraph(c,product["purpose"],42,H-91,W-84,size=10)
        image_height=(280 if r["is_product"] else 300)-max(0,len(data["parts"])-3)*24
        image_bottom=H-125-image_height
        c.drawImage(ImageReader(str(r["preview"])),42,image_bottom,width=W-84,height=image_height,preserveAspectRatio=True,anchor="c")
        paragraph(c,"STL-derived CAD view. One of each unique part; see quantities below. This is not a photograph.",42,image_bottom-5,W-84,size=8)
        y=image_bottom-31;c.setFillColor(INK);c.rect(42,y-18,W-84,20,fill=1,stroke=0)
        c.setFillColor(colors.white);c.setFont("Helvetica-Bold",9)
        c.drawString(48,y-12,"Printable part / quantity");c.drawString(255,y-12,"X x Y x Z / mm");c.drawRightString(W-48,y-12,"Solid cm3")
        y-=24
        for part in data["parts"]:
            meta=part.get("metadata",{});dims=part["cad"]["extents_mm"]
            c.setFillColor(INK);c.setFont("Helvetica",8.5)
            c.drawString(48,y-10,part["name"]+f' / {meta.get("quantity",1)}')
            c.drawString(255,y-10," x ".join(f"{d:.2f}" for d in dims))
            c.drawRightString(W-48,y-10,f'{part["cad"]["volume_mm3"]/1000:.2f}')
            c.setStrokeColor(PALE);c.line(42,y-16,W-42,y-16);y-=20
        y-=8
        status="Solid, STL and family geometry PASS" if r["qualified"] else "UNQUALIFIED DRAFT - pending checks"
        y=paragraph(c,status+". All supplied parts print at Z=0 in the indicated orientation.",42,y,W-84,size=9,color=TEAL)
        notes=[]
        for part in data["parts"]:
            meta=part.get("metadata",{})
            for k in ("handling","effect_plate_orientation","insertion","join","support_assumption","contact","support_policy"):
                if k in meta and str(meta[k]) not in notes: notes.append(str(meta[k]))
        for note in notes[:1 if r["is_product"] else 2]: y=paragraph(c,note,42,y-8,W-84,size=8.5)
        selected=[]
        for item in product.get("key_parameters",[]):
            value=data["parameters"][item["key"]]
            formatted=json.dumps(value,separators=(", ",": ")) if isinstance(value,(list,dict)) else str(value)
            selected.append(f'{item["label"]}: {formatted} {item["unit"]}')
        if selected:
            y=paragraph(c,"Configuration: "+"; ".join(selected)+". These are source settings; measured clearances are in the validation receipt.",42,y-8,W-84,size=8.5)
        if r["slices"]:
            base_slices={s["part"]:s for s in r["slices"] if not s["supports_enabled"]}
            masses=[]
            for part in data["parts"]:
                value=base_slices.get(part["name"],{}).get("slicer_filament_used_g")
                try: masses.append(float(value)*part.get("metadata",{}).get("quantity",1))
                except (TypeError,ValueError): break
            mass_note=f" Complete listed quantities: {sum(masses):.1f} g estimated, supports disabled." if len(masses)==len(data["parts"]) else ""
            support_slices={s["part"]:s for s in r["slices"] if s["supports_enabled"]}
            support_parts=[part["name"] for part in data["parts"] if support_slices.get(part["name"],{}).get("support_deposited_path_length_mm",0)>1e-6]
            if support_parts and all(part["name"] in support_slices for part in data["parts"]):
                support_mass=sum(float(support_slices[part["name"]]["slicer_filament_used_g"])*part.get("metadata",{}).get("quantity",1) for part in data["parts"])
                mass_note+=f" Automatic-support evaluation: {support_mass:.1f} g total; paths generated on "+", ".join(support_parts)+"."
            y=paragraph(c,"Actual generic 0.6 mm PrusaSlicer evaluation is included in the delivery's slicing directory."+mass_note+" Profile-specific estimates and layer views require review before printing.",42,y-8,W-84,size=8.5)
        else:
            y=paragraph(c,"No slicer result is included for this page at generation time. Mesh checks are not slicer qualification.",42,y-8,W-84,size=8.5)
        text_bottom=paragraph(c,"Measure the real tools, set params.json, and print the relevant coupon first. Fit, loaded stability, impact/creep resistance and strength require physical testing.",42,min(y-10,125),W-84,size=8.5)
        if text_bottom<82: raise ValueError(f"Catalogue content overlaps footer: {family}/{variant}")
        link=f"https://github.com/techrote/slopCAD/tree/renaissance/industrial-fabrication-002/projects/{family}/{variant}"
        c.setFillColor(TEAL);c.setFont("Helvetica",8);c.drawString(42,66,"Source, parameters, instructions and per-part validation receipts")
        c.linkURL(link,(42,63,W-42,77),relative=0)
        footer(page);c.showPage()
    page=len(records)+2
    for r in records:
        if not r["assembly_preview"]: continue
        W,H=A4;c.setPageSize((W,H));family,variant=r["key"]
        c.setFillColor(TEAL);c.setFont("Helvetica",9);c.drawString(42,H-42,"ASSEMBLY / "+family.upper().replace("-"," "))
        c.setFillColor(INK);c.setFont("Helvetica-Bold",20);c.drawString(42,H-73,r["product"]["title"])
        paragraph(c,"Actual STL components placed at their recorded assembly coordinates, including repeated component quantities and recorded rotations.",42,H-94,W-84,size=10)
        c.drawImage(ImageReader(str(r["assembly_preview"])),42,H-525,width=W-84,height=390,preserveAspectRatio=True,anchor="c")
        dims=" x ".join(f"{v:.2f}" for v in r["assembly_extents_mm"])
        y=paragraph(c,"Assembled envelope: "+dims+" mm. Individual printable-part dimensions are on the product page.",42,H-545,W-84,size=10,color=TEAL)
        y=paragraph(c,"Assembly checks establish declared bearing contact and zero interference. Printed fit, installed hardware, stability and applied loads remain unqualified.",42,y-16,W-84,size=10)
        paragraph(c,"Print the separate STL files and the stated quantities. This view is a geometry-derived assembly illustration; it does not include a physical instrument or a manufactured sample.",42,y-16,W-84,size=10)
        footer(page);page+=1;c.showPage()
    # Landscape evidence pages retain legible labels on the actual multi-panel
    # slice plots. All other per-part plots remain in the delivery directories.
    evidence=[]
    for family,variant,caption in [
        ("tool-access-systems","rotary-cutter-vault","Inspect the protective cover, cutter clearance and actual first layers."),
        ("measurement-assembly-fixtures","pcb-slide-cradle","Inspect the sliding support, measured hardware passages and first-layer seating."),
        ("bench-service-systems","spool-payout-cradle","Inspect axle/cradle print orientation, bearing regions and support generation."),
    ]:
        r=next((r for r in records if r["key"]==(family,variant)),None)
        if r:
            part=max(r["manifest"]["parts"],key=lambda p:p["cad"]["volume_mm3"])["name"]
            evidence.append((family,variant,part,caption))
    for family,variant,part,caption in evidence:
        stem=f"{family}--{variant}--{part}"
        for kind,path in (("Actual slicer layers",args.output/"slicing"/(stem+"-layers.png")),
                          ("Representative mesh sections",sections/(stem+".png"))):
            if not path.exists(): continue
            W,H=landscape(A4);c.setPageSize((W,H))
            c.setFillColor(TEAL);c.setFont("Helvetica",9);c.drawString(42,H-36,family.upper().replace("-"," "))
            c.setFillColor(INK);c.setFont("Helvetica-Bold",19);c.drawString(42,H-64,kind+" / "+part)
            paragraph(c,caption,42,H-80,W-84,size=9)
            c.drawImage(ImageReader(str(path)),42,92,width=W-84,height=H-205,preserveAspectRatio=True,anchor="c")
            paragraph(c,"The complete delivery contains per-part plots and hash-bound receipts. These images show computed geometry/toolpaths; physical print performance is untested.",42,79,W-84,size=8.5)
            footer(page);page+=1;c.showPage()
    c.save()
    import fitz
    with fitz.open(pdf) as document:
        document[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(args.output/"catalogue-cover.png")
    # A self-contained visual index complements the portable PDF.
    cards=[]
    for r in records:
        encoded=base64.b64encode((r["assembly_preview"] or r["preview"]).read_bytes()).decode()
        family,variant=r["key"]
        dims="; ".join(p["name"]+f' / quantity {p.get("metadata",{}).get("quantity",1)}: '+" x ".join(f"{v:.2f}" for v in p["cad"]["extents_mm"])+" mm" for p in r["manifest"]["parts"])
        url=f"https://github.com/techrote/slopCAD/tree/renaissance/industrial-fabrication-002/projects/{family}/{variant}"
        assembly_html=""
        if r["assembly_preview"]:
            assembly_encoded=base64.b64encode(r["preview"].read_bytes()).decode()
            assembly_html=f'<details><summary>Separate printable parts</summary><img src="data:image/png;base64,{assembly_encoded}" alt="Separate printable parts rendered from the delivered STL files"></details>'
        cards.append(f'<article data-family="{family}"><img src="data:image/png;base64,{encoded}" alt="Actual STL geometry of {html.escape(r["product"]["title"])}"><div class="content"><small>{family}</small><h2>{html.escape(r["product"]["title"])}</h2><p>{html.escape(r["product"]["purpose"])}</p><p class="dims">{html.escape(dims)}</p><a href="{url}">Source, STL, STEP and instructions</a>{assembly_html}<details><summary>Editable parameters</summary><pre>{html.escape(json.dumps(r["manifest"]["parameters"],indent=2))}</pre></details></div></article>')
    html_text='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SLOPCAD fabrication catalogue</title><style>body{margin:0;background:#eef3f4;color:#173039;font:16px system-ui,sans-serif}header{background:#173039;color:white;padding:48px 5vw}h1{font-size:42px;margin:0 0 10px}main{padding:24px 4vw;display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:24px}article{background:white;border-radius:8px;overflow:hidden}img{width:100%;display:block}.content{padding:22px}h2{margin:8px 0 12px;font-size:24px}small,.dims{color:#52666d}.dims{font-size:13px}p{line-height:1.6}a{color:#176d79}pre{overflow:auto;font-size:12px}details{margin-top:18px}footer{padding:24px 5vw}</style><header><h1>SLOPCAD</h1><h2>Industrial Fabrication Renaissance II</h2><p>Twelve useful products, three families, editable CAD. Actual mesh-derived previews.</p><p>Experimental / Draft / HOLD. All models are unprinted; fit and strength remain provisional.</p></header><main>'+''.join(cards)+'</main><footer>Primary views show assemblies at recorded poses where applicable. Expand each card to see separate printable pieces; all views use independent scales. Every source folder includes its parameters, orientation and measurement checklist. The complete delivery includes critical mesh sections and actual slicer evidence where available.</footer></html>'
    (args.output/"SLOPCAD-industrial-fabrication-002-catalogue.html").write_text(html_text)
    receipt={"status":"DRAFT" if args.allow_unqualified else "PASS","products_present":len(grid),
        "variants":len(records),"pdf_sha256":digest(pdf),"missing_products":sorted(missing),
        "preview_source_hashes":{f'{r["key"][0]}/{r["key"][1]}':r["manifest"]["parts"] for r in records}}
    (args.output/"catalogue-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({k:v for k,v in receipt.items() if k!="preview_source_hashes"}))


if __name__=="__main__": main()
