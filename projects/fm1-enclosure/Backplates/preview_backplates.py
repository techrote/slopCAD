"""Preview each generated true STEP plate, same isometric camera/scale."""
import sys
from pathlib import Path
import numpy as np,cadquery as cq
from PIL import Image,ImageDraw,ImageFont
p=Path(sys.argv[1]);W,H=850,560
im=Image.new('RGB',(W*2,H*2),(30,35,43))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26)
def draw(shape):
 v,t=shape.tessellate(.22,.18);v=np.array([x.toTuple() for x in v]);tri=v[np.array(t)]
 V=np.array([.35,-.75,1.5]);V/=np.linalg.norm(V);R=np.cross([0,0,1],V);R/=np.linalg.norm(R);U=np.cross(V,R)
 center=np.array([0,0,1.5]);Q=tri-center
 p=np.stack((Q@R,-Q@U),axis=-1)*2.9+[W/2,H/2+20];dep=(Q@V).mean(1)
 n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
 n*=np.where(n@V<0,-1,1)[:,None];light=np.array([-.35,-.45,1]);light/=np.linalg.norm(light)
 shade=.47+.53*np.clip(n@light,0,1)
 out=Image.new('RGB',(W,H),(30,35,43));dr=ImageDraw.Draw(out)
 for i in np.argsort(dep):dr.polygon([tuple(x) for x in p[i]],fill=tuple((np.array([143,177,190])*shade[i]).astype(int)))
 return out
for i,case in enumerate(['R07','R07-Slot']):
 for j,kind in enumerate(['solid','window']):
  s=cq.importers.importStep(str(p/f'FM1-{case}-Backplate-{kind}.step')).val()
  panel=draw(s);dr=ImageDraw.Draw(panel);dr.text((20,14),f'{case} / {kind} • 3 mm • Ø6.4 corner mounts',fill=(233,239,244),font=font);im.paste(panel,(W*j,H*i))
im.save(p/'FM1-R07-Backplates-preview.png')
