import math,sys,json
from pathlib import Path
import cadquery as cq,numpy as np
from PIL import Image,ImageDraw,ImageFont
folder=Path(sys.argv[1] if len(sys.argv)>1 else 'out'); d=json.loads((folder/'validation.json').read_text()); W,D,T=d['body_mm']; BASE=d['base_z'];TOP=d['top_z']
rear=cq.importers.importStep(str(folder/'FM1-R06-rear.step')).val().translate((0,0,BASE))
front=cq.importers.importStep(str(folder/'FM1-R06-front.step')).val().translate((0,0,-TOP)).rotate((0,0,0),(1,0,0),180)
device=cq.Workplane('XY').rect(W,D).extrude(T).edges('|Z').fillet(8).val()
# add approximate knob cylinders, only as schematic context; not part of CAD.
# no guessed control coordinates in final files, keep body blank.
def render(things,cam,focus):
    w,h=1050,720; scale=4.45
    cam=np.array(cam,float);foc=np.array(focus,float)
    direction=(cam-foc);direction/=np.linalg.norm(direction)
    right=np.cross([0,0,1],direction);right/=np.linalg.norm(right)
    up=np.cross(direction,right)
    depth=np.full((h,w),-1.e10,np.float32)
    im=np.tile(np.linspace(36,24,h)[:,None,None],(1,w,3)).astype(np.uint8);im[:,:,1]+=6;im[:,:,2]+=12
    light=direction*.60+up*.7-right*.4;light/=np.linalg.norm(light)
    for shape,col in things:
       v,tt=shape.tessellate(.35,.25);v=np.array([p.toTuple() for p in v],float)-foc;ts=np.array(tt)
       xp=v@right*scale+w/2;yp=-v@up*scale+h/2;zp=v@direction
       ps=np.column_stack([xp,yp,zp]);tri=ps[ts];world=v[ts]
       normals=np.cross(world[:,1]-world[:,0],world[:,2]-world[:,0]);normals/=np.linalg.norm(normals,axis=1,keepdims=True)+1e-12
       # OCCT triangulation orientation can differ per face. Face the viewer for shade, not occlusion.
       normals*=np.where(normals@direction<0,-1,1)[:,None]
       shade=.54+.46*np.maximum(0,normals@light)
       for i,tr in enumerate(tri):
           x0=max(0,int(math.floor(tr[:,0].min())));x1=min(w-1,int(math.ceil(tr[:,0].max())))
           y0=max(0,int(math.floor(tr[:,1].min())));y1=min(h-1,int(math.ceil(tr[:,1].max())))
           if x1<x0 or y1<y0:continue
           a,b,c=tr;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
           if abs(den)<1e-10:continue
           yy,xx=np.ogrid[y0:y1+1,x0:x1+1];xx=xx+.5;yy=yy+.5
           wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den
           wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;wc=1-wa-wb
           z=wa*a[2]+wb*b[2]+wc*c[2];region=depth[y0:y1+1,x0:x1+1];ok=(wa>=-1e-5)&(wb>=-1e-5)&(wc>=-1e-5)&(z>region)
           if ok.any():
               region[ok]=z[ok]
               im[y0:y1+1,x0:x1+1][ok]=np.clip(np.array(col)*shade[i],0,255)
    return Image.fromarray(im)
a=render([(rear,(102,121,130)),(front,(167,189,199)),(device,(46,50,55))],(255,-280,245),(0,0,7))
b=render([(rear,(102,121,130)),(front,(167,189,199)),(device,(46,50,55))],(260,310,145),(0,0,7))
c=render([(rear,(102,121,130))],(250,290,280),(0,0,6))
e=render([(rear,(102,121,130)),(front.translate((0,0,24)),(167,189,199))],(230,-290,260),(0,0,18))
im=Image.new('RGB',(2100,1560),(26,30,38))
for pic,x,y in [(a,0,60),(b,1050,60),(c,0,840),(e,1050,840)]:im.paste(pic,(x,y))
dr=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30)
for msg,x,y in [('R06 | Front / recessed sides',40,15),('Rear connector relief',1090,15),('Rear fillet / positive keys',40,795),('Separated front and rear; locating keys',1090,795)]:dr.text((x,y),msg,font=font,fill='#e3f0f3')
im.resize((1680,1248),Image.Resampling.LANCZOS).save(folder/'FM1-R06-preview.png')
