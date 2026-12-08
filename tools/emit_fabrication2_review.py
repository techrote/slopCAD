#!/usr/bin/env python3
"""Emit a compact actual-render contact sheet into hosted review logs."""
import argparse,base64,hashlib,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--family",required=True)
    a=ap.parse_args();out=ROOT/"build/industrial-fabrication-002"
    products=[p for p in json.loads((ROOT/"docs/industrial-fabrication-collection-002.json").read_text())["products"] if p["family"]==a.family]
    index={(p["family"],p["variant"]):p for p in json.loads((out/"previews/preview-index.json").read_text())}
    sheet=Image.new("RGB",(1440,330*len(products)+70),"#eef4f5");draw=ImageDraw.Draw(sheet)
    try: font=ImageFont.truetype("DejaVuSans.ttf",18)
    except OSError: font=ImageFont.load_default()
    draw.text((24,20),a.family+" / actual STL renders / unprinted",fill="#173039",font=font)
    source_images={}
    for row,p in enumerate(products):
        info=index[(a.family,p["variant"])]
        for col,key in enumerate(("image","assembled_image")):
            name=info.get(key,info["image"]);path=out/"previews"/name
            source_images[name]=hashlib.sha256(path.read_bytes()).hexdigest()
            img=Image.open(path).convert("RGB");img.thumbnail((690,280))
            x=20+720*col;y=70+330*row
            sheet.paste(img,(x+(690-img.width)//2,y))
            draw.text((x,y+285),p["title"]+(" / parts" if col==0 else " / assembly"),fill="#173039",font=font)
    dest=out/"previews"/(a.family+"--review-sheet.png");sheet.save(dest)
    raw=dest.read_bytes()
    print("SLOPCAD_REVIEW_IMAGE "+json.dumps({"family":a.family,"filename":dest.name,"sha256":hashlib.sha256(raw).hexdigest(),"sources":source_images,"png_base64":base64.b64encode(raw).decode()}),flush=True)
if __name__=="__main__":main()
