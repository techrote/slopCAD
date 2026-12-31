from pathlib import Path
import numpy as np,json,struct,hashlib
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ndi
import argparse
p=Path(__file__).parent
ap=argparse.ArgumentParser();ap.add_argument('input',type=Path);a=ap.parse_args()
def load(f):
 b=f.read_bytes();return np.frombuffer(b,offset=84,count=struct.unpack_from('<I',b,80)[0],dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')])['v'].astype(np.float32)
mouse=load(a.input);stand=load(p/'Logitech-G602-Cradle-R03-actual.stl')
lo=mouse.reshape(-1,3).min(0);hi=mouse.reshape(-1,3).max(0)
summary=json.loads((p/'G602-Cradle-R03-actual.json').read_text())
aux=np.load(p/'preview-shape.npz');zoff=float(aux['offset']);angle=float(aux['lean']);c=np.cos(np.deg2rad(angle));s=np.sin(np.deg2rad(angle))
q=hi[1]-mouse[...,1];t=mouse[...,2]-(lo[2]+hi[2])/2;x=mouse[...,0]-(lo[0]+hi[0])/2
def transform(q,t,x): return np.stack((x,s*q+c*t,c*q-s*t+zoff),axis=-1)
mw=transform(q,t,x)
# Final reimported mesh occupancy: deterministic actual surface sampling of each
# seventh triangle, 6 insertion shifts; independent of generator scalar field.
r=vtk.vtkSTLReader();r.SetFileName(str(p/'Logitech-G602-Cradle-R03-actual.stl'));r.MergingOn();r.Update();poly=r.GetOutput()
selector=vtk.vtkSelectEnclosedPoints()
selector.SetSurfaceData(poly);selector.SetTolerance(1e-7);selector.CheckSurfaceOn()
sample=np.concatenate([mw[::7].reshape(-1,3),mw[::7].mean(1)],axis=0)
checks=[]
for sh in [0.,7.,18.,35.,54.,70.]:
 points=sample+np.array([0.,s*sh,c*sh],np.float32)
 # Outside the bounding box is trivially not inside; retain a useful count.
 bounds=np.array(poly.GetBounds()).reshape(3,2)
 inside_box=np.all((points>=bounds[:,0])&(points<=bounds[:,1]),axis=1);pts=points[inside_box]
 vp=vtk.vtkPoints();vp.SetData(numpy_to_vtk(pts,deep=True));target=vtk.vtkPolyData();target.SetPoints(vp)
 selector.SetInputData(target);selector.Update()
 inside=vtk_to_numpy(selector.GetOutput().GetPointData().GetArray('SelectedPoints'))
 n=int(inside.sum());checks.append(dict(shift_mm=sh,tested_mesh_points=len(pts),outside_bbox=len(points)-len(pts),inside_stand=n));print(checks[-1],flush=True);assert n==0
# Floor witness: locate actual deepest cavity projected x/y using generator
# field then ray-intersect the final STL, reporting actual measured thickness.
qg=aux['qg'];tg=aux['tg'];xg=aux['xg'];D=aux['data'].max(2);locs=[]
for axis in [0,1]:
 A=np.take(D,np.arange(D.shape[axis]-1),axis=axis);B=np.take(D,np.arange(1,D.shape[axis]),axis=axis)
 ii,jj=np.where((A>0)!=(B>0));f=-A[ii,jj]/(B[ii,jj]-A[ii,jj])
 Q=qg[ii]+(f*(qg[1]-qg[0]) if axis==0 else 0);T=tg[jj]+(f*(tg[1]-tg[0]) if axis==1 else 0)
 zz=c*Q-s*T+zoff;idx=np.argsort(zz)[:32]
 for k in idx:
  qi=(Q[k]-qg[0])/(qg[1]-qg[0]);ti=(T[k]-tg[0])/(tg[1]-tg[0])
  F=ndi.map_coordinates(aux['data'],[np.full(len(xg),qi),np.full(len(xg),ti),np.arange(len(xg))],order=1,mode='nearest');xi=int(np.argmax(F));locs.append([float(xg[xi]),float(s*Q[k]+c*T[k])])
tree=vtk.vtkOBBTree();tree.SetDataSet(poly);tree.BuildLocator()
floor_rays=[]
for xx,yy in locs:
 pts=vtk.vtkPoints()
 tree.IntersectWithLine((xx,yy,-2),(xx,yy,80),pts,None)
 zvals=sorted([pts.GetPoint(i)[2] for i in range(pts.GetNumberOfPoints())])
 if len(zvals)>=2 and zvals[0]<.15 and .1<zvals[1]<4:
  floor_rays.append(float(zvals[1]-zvals[0]))
print('actual floor ray thickness min/median',min(floor_rays),np.median(floor_rays),flush=True)
assert .80<=min(floor_rays)<=1.25
summary['final_mesh_intrusion_samples']=checks;summary['floor_ray_min_mm']=min(floor_rays);summary['floor_ray_median_mm']=float(np.median(floor_rays));summary['floor_rays']=len(floor_rays)
(p/'G602-Cradle-R03-actual.json').write_text(json.dumps(summary,indent=2))
# Render exact geometry with an orthographic CPU painter. Include true source
# mesh in occupied view; no texture reconstruction or silhouette replacement.
def draw(tris,colors,eye,center,scale,W,H):
 V=np.array(eye,float);V/=np.linalg.norm(V);R=np.cross(V,[0,0,1]);R/=np.linalg.norm(R);U=np.cross(R,V)
 Q=tris-center;pix=np.stack((Q@R,-Q@U),axis=-1)*scale+np.array([W/2,H/2])
 depth=(Q@V).mean(1)
 norm=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-10)
 light=np.array([-0.5,-.6,1.]);light/=np.linalg.norm(light)
 factor=.33+.66*np.clip(norm@light,0,1)
 cols=(colors*factor[:,None]+14).clip(0,255).astype(np.uint8)
 ids=np.where(norm@V>1e-7)[0];ids=ids[np.argsort(depth[ids])]
 im=Image.new('RGB',(W,H),(236,240,244));dr=ImageDraw.Draw(im)
 for k in ids:dr.polygon([tuple(pt) for pt in pix[k]],fill=tuple(cols[k]))
 return im
W,H=820,780
colstand=np.tile([62,159,184],(len(stand),1));colmouse=np.tile([77,81,89],(len(mw),1))
views=[draw(stand,colstand,[1.25,-1.6,1.2],[0,7,37],5.5,W,H),draw(np.concatenate([stand,mw]),np.concatenate([colstand,colmouse]),[1.4,1.8,0.85],[0,14,64],4.7,W,H),draw(stand,colstand,[.2,-.6,1.8],[0,5,34],6.1,W,H)]
img=Image.new('RGB',(W*3, H+66),(236,240,244));dr=ImageDraw.Draw(img)
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',28)
except Exception: font=ImageFont.load_default()
for i,(v,label) in enumerate(zip(views,['R03 | empty cradle','R03 | actual source mesh seated','R03 | opening and relief'])):
 img.paste(v,(W*i,0));dr.text((W*i+20,H+16),label,fill=(30,47,62),font=font)
img.save(p/'Logitech-G602-Cradle-R03-preview.png')
