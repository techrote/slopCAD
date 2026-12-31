#!/usr/bin/env python3
"""Generate a conservative, source-mesh-driven G602 heel-first swept cradle.
Python 3 + numpy scipy VTK Pillow. Default input is user-owned decoded STL.
"""
import argparse,hashlib,json,struct,time
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy

ap=argparse.ArgumentParser()
ap.add_argument('input',type=Path)
ap.add_argument('--out',type=Path,default=Path(__file__).parent)
ap.add_argument('--step',type=float,default=.34)
ap.add_argument('--clearance',type=float,default=.95)
ap.add_argument('--depth',type=float,default=72.)
ap.add_argument('--lean',type=float,default=12.)
ap.add_argument('--wall',type=float,default=2.85)
ap.add_argument('--floor',type=float,default=1.)
args=ap.parse_args();P=args.out;P.mkdir(parents=True,exist_ok=True)
h=args.step;dep=args.depth;wall=args.wall
src=args.input.read_bytes();digest=hashlib.sha256(src).hexdigest()
nt=struct.unpack_from('<I',src,80)[0]
assert len(src)==84+50*nt
r=np.frombuffer(src,offset=84,dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')])['v'].astype(np.float32)
lo=r.reshape(-1,3).min(0);hi=r.reshape(-1,3).max(0)
# Actual heel = +source-Y; original button split = -source-Y. x side-to-side;
# t is source vertical thickness, centered. q measured heel toward buttons.
xmid=(lo[0]+hi[0])/2;tcenter=(lo[2]+hi[2])/2
v=np.stack((hi[1]-r[...,1],r[...,2]-tcenter,r[...,0]-xmid),axis=-1)
print('exact source',digest,nt,'bounds mm',lo,hi,flush=True)
# Grid is q,t,x. Each slab hull encloses all actual triangle/slab intersections
# and includes half a grid diagonal to remain conservative under voxelisation.
qg=np.arange(-10,dep+17+h*.5,h,dtype=np.float32)
tg=np.arange(-33,33+h*.5,h,dtype=np.float32)
xg=np.arange(-53,53+h*.5,h,dtype=np.float32)
xx,tt=np.meshgrid(xg,tg,indexing='xy')
vgmin=v[:,:,0].min(1);vgmax=v[:,:,0].max(1)
seed=np.zeros((len(qg),len(tg),len(xg)),bool)
last=None
for k,q in enumerate(qg):
 if q < -h*.5:continue
 if q>dep+h:
  seed[k]=last;continue
 a=q-h*.51;b=q+h*.51
 f=v[(vgmin<=b)&(vgmax>=a)]
 if not len(f):continue
 qf=f[...,0];samples=[f[(qf>=a)&(qf<=b)][:,1:]]
 for level in [a,b]:
  for e0,e1 in [(0,1),(1,2),(2,0)]:
   A=f[:,e0];B=f[:,e1];d=B[:,0]-A[:,0]
   use=((A[:,0]<=level)&(B[:,0]>=level)|(A[:,0]>=level)&(B[:,0]<=level))&(abs(d)>1e-9)
   U=A[use];V=B[use];p=(level-U[:,0])/(V[:,0]-U[:,0])
   samples.append(U[:,1:]+p[:,None]*(V[:,1:]-U[:,1:]))
 pts=np.concatenate(samples)
 if len(pts)<3:continue
 hull=ConvexHull(pts)
 # Hull defined in t,x coordinates. Restrict raster test to hull bounding box.
 mn=pts.min(0)-h;mx=pts.max(0)+h
 j0=max(0,int(np.floor((mn[0]-tg[0])/h)));j1=min(len(tg),int(np.ceil((mx[0]-tg[0])/h))+1)
 i0=max(0,int(np.floor((mn[1]-xg[0])/h)));i1=min(len(xg),int(np.ceil((mx[1]-xg[0])/h))+1)
 T=tt[j0:j1,i0:i1];X=xx[j0:j1,i0:i1];mask=np.ones(T.shape,bool)
 for aa,bb,cc in hull.equations:
  mask &= aa*T+bb*X+cc <= h*np.sqrt(.5)
 seed[k,j0:j1,i0:i1]=mask;last=seed[k].copy()
# True heel-first straight insertion is the union of lower cross-sections at
# each higher q. This excludes undercuts along the insertion vector.
swept=np.maximum.accumulate(seed,axis=0)
d=(ndi.distance_transform_edt(swept,sampling=h)-ndi.distance_transform_edt(~swept,sampling=h)).astype(np.float32)
d=ndi.gaussian_filter(d,.70)+args.clearance
# Last 12 mm wide lead-in; upper swept envelope continues past the lip.
d+= (1.8*np.clip((qg-(dep-12))/12,0,1))[:,None,None]
# exact mesh-based distance checks at all vertices, edge midpoints, centroids
def sample(a):
 coords=[(a[:,i]-g[0])/h for i,g in enumerate((qg,tg,xg))]
 return ndi.map_coordinates(d,coords,order=1,mode='constant',cval=-50)
clearance_receipts=[]
for kind,part in [('vertices',v.reshape(-1,3)),('edge01',(v[:,0]+v[:,1])/2),('edge12',(v[:,1]+v[:,2])/2),('edge20',(v[:,2]+v[:,0])/2),('centroids',v.mean(1))]:
 for sh in [0.,7.,18.,35.,54.,70.]:
  a=part[part[:,0]+sh<=dep+.05].copy()
  if not len(a):continue
  a[:,0]+=sh
  m=sample(a)
  clearance_receipts.append({'point_kind':kind,'shift_mm':sh,'samples':len(m),'minimum_field_mm':float(m.min()),'intrusions':int(np.sum(m<0))})
assert all(x['intrusions']==0 for x in clearance_receipts),clearance_receipts
print('all actual sampled insertion envelopes clear at six shifts; worst',min(x['minimum_field_mm'] for x in clearance_receipts),flush=True)
# Compute deepest point of the continuous local cavity field (linear sampling)
# using its 2D max-over-width contour, then place it exactly 1 mm above bed.
c=np.cos(np.deg2rad(args.lean));s=np.sin(np.deg2rad(args.lean))
D=d.max(2)
p=[]
for axis in [0,1]:
 A=np.take(D,np.arange(D.shape[axis]-1),axis=axis);B=np.take(D,np.arange(1,D.shape[axis]),axis=axis)
 ii,jj=np.where((A>0)!=(B>0));f=-A[ii,jj]/(B[ii,jj]-A[ii,jj])
 Q=qg[ii]+(f*h if axis==0 else 0);T=tg[jj]+(f*h if axis==1 else 0)
 p.append(c*Q-s*T)
minz=min(float(x.min()) for x in p)
zoff=args.floor-minz
print('cavity minimum q/t projected offset',minz,'z offset',zoff,flush=True)
# World coords; q forward/up with lean toward positive Y. A shallow oval
# footprint with thickened perimeter and continuous curved walls.
X=np.arange(-54,54+h*.5,h,dtype=np.float32)
Y=np.arange(-43,54+h*.5,h,dtype=np.float32)
Z=np.arange(-1.4,dep+15+h*.5,h,dtype=np.float32)
XX,YY=np.meshgrid(X,Y,indexing='xy')
ellipse=(1-np.sqrt((XX/48)**2+((YY-5)/38.5)**2))*38.5
fillet_radius=12.0
plate_top=1.8
field=np.empty((len(Z),len(Y),len(X)),np.float32)
cavity_min_grid=100.
for iz,z in enumerate(Z):
 q=c*(z-zoff)+s*YY
 t=c*YY-s*(z-zoff)
 dist=ndi.map_coordinates(d,[(q-qg[0])/h,(t-tg[0])/h,(XX-xg[0])/h],order=1,mode='constant',cval=-50)
 if np.any((dist>=0)&(q<=dep)): cavity_min_grid=min(cavity_min_grid,float(z))
 shell=np.minimum.reduce([dist+wall,-dist,dep-q,np.full_like(q,z)])
 # Circular tangent fillet: z=plate_top to plate_top+r. Outside the
 # swept outer wall the reach decreases from r to zero along a quarter circle.
 # Adapt radius by available footprint at each location; the circular reach
 # never reaches the nominal plate boundary above its tangent plane.
 plate=np.minimum.reduce([ellipse,np.full_like(q,z),np.full_like(q,plate_top-z)])
 a=dist+wall
 local_radius=np.clip(ellipse+np.maximum(-a,0),0,fillet_radius)
 dz=max(0.,float(z)-plate_top)
 remaining=np.maximum(local_radius-dz,0)
 reach=local_radius-np.sqrt(np.maximum(local_radius**2-remaining**2,0))
 fillet=np.minimum.reduce([a+reach,ellipse,dep-q,np.full_like(q,z),np.full_like(q,plate_top+fillet_radius-z)])
 # A deep rounded underside window improves finger access and avoids sensor contact.
 slot=3.8-np.sqrt(np.maximum(np.abs(XX)-11.2,0)**2+np.maximum(31-q,0)**2)
 slot=np.minimum.reduce([slot,-(t+12.0),np.full_like(q,z-7.5)])
 f=np.minimum(np.maximum.reduce([shell,plate,fillet]),-dist)
 f=np.minimum(f,-slot)
 field[iz]=np.minimum(f,z)
inside=field>0
L,nl=ndi.label(inside);sizes=np.bincount(L.ravel());sizes[0]=0
print('solid voxels',inside.sum(),'components',nl,'largest',sizes.max(),'grid floor',cavity_min_grid,flush=True)
assert sizes.max()==inside.sum()
# Contour directly from positive solid signed scalar; not a tessellated fake STEP.
im=vtk.vtkImageData();im.SetDimensions(len(X),len(Y),len(Z));im.SetOrigin(float(X[0]),float(Y[0]),float(Z[0]));im.SetSpacing(h,h,h)
im.GetPointData().SetScalars(numpy_to_vtk(field.ravel(),deep=True))
fe=vtk.vtkFlyingEdges3D();fe.SetInputData(im);fe.SetValue(0,0);fe.ComputeNormalsOn();fe.Update()
clean=vtk.vtkCleanPolyData();clean.SetInputConnection(fe.GetOutputPort());clean.Update()
norm=vtk.vtkPolyDataNormals();norm.SetInputConnection(clean.GetOutputPort());norm.ConsistencyOn();norm.AutoOrientNormalsOn();norm.SplittingOff();norm.Update()
tri=vtk.vtkTriangleFilter();tri.SetInputConnection(norm.GetOutputPort());tri.PassLinesOff();tri.PassVertsOff();tri.Update()
poly=tri.GetOutput()
def qualify(p):
 e=vtk.vtkFeatureEdges();e.SetInputData(p);e.BoundaryEdgesOn();e.NonManifoldEdgesOn();e.FeatureEdgesOff();e.ManifoldEdgesOff();e.Update()
 cc=vtk.vtkPolyDataConnectivityFilter();cc.SetInputData(p);cc.SetExtractionModeToAllRegions();cc.Update()
 m=vtk.vtkMassProperties();m.SetInputData(p);m.Update()
 return dict(tris=p.GetNumberOfPolys(),bad_edges=e.GetOutput().GetNumberOfCells(),regions=cc.GetNumberOfExtractedRegions(),volume_cm3=m.GetVolume()/1000,bounds=list(p.GetBounds()))
orig=qualify(poly);print('original',orig,flush=True);assert orig['bad_edges']==0 and orig['regions']==1
# Reduce triangles while checking topology and dimensional drift. This file
# remains an STL mesh suitable for printing, no analytic STEP claim.
dec=vtk.vtkDecimatePro();dec.SetInputData(poly);dec.SetTargetReduction(.80);dec.PreserveTopologyOn();dec.SplittingOff();dec.BoundaryVertexDeletionOff();dec.SetMaximumError(.00045);dec.Update()
candidate=dec.GetOutput();rec=qualify(candidate);print('compact',rec,flush=True)
if rec['bad_edges']==0 and rec['regions']==1 and abs(rec['volume_cm3']-orig['volume_cm3'])<.10 and max(abs(a-b) for a,b in zip(orig['bounds'],rec['bounds']))<.15:
 poly=candidate
else:rec=orig
out=P/'Logitech-G602-Cradle-R03-actual.stl';w=vtk.vtkSTLWriter();w.SetInputData(poly);w.SetFileName(str(out));w.SetFileTypeToBinary();assert w.Write()
reread=vtk.vtkSTLReader();reread.SetFileName(str(out));reread.MergingOn();reread.Update();rr=qualify(reread.GetOutput());print('re-import',rr,flush=True);assert rr['bad_edges']==0 and rr['regions']==1
# Signed field intrusion qualification includes exact source surface samples
# and monotone insertion proof; record no claim of printed tolerance.
summary=dict(source_sha256=digest,source_bytes=len(src),source_triangle_count=nt,source_bounds=[lo.tolist(),hi.tolist()],source_spans_mm=(hi-lo).tolist(),source_orientation='heel +source Y, nose -source Y, source X lateral, source Z thick',nominal_floor_mm=args.floor,continuous_cavity_min_z_mm=float(minz+zoff),grid_cavity_min_z_mm=cavity_min_grid,base_width_depth_mm=[96,77],fillet_max_radius_mm=fillet_radius,plate_top_mm=plate_top,clearance_mm=args.clearance,wall_offset_mm=wall,depth_mm=dep,lean_deg=args.lean,lead_in_flare_mm=1.8,source_slice_step_mm=h,insertion_sweep='Conservative convex hull of actual triangles clipped to each longitudinal slab, then cumulative union heel to lip. Each earlier cross-section remains contained at higher q; flare grows monotonically. Source-sample checks use actual vertices, all three edge midpoints and triangle centroids at six insertion positions. No scale calibration.',sample_checks=clearance_receipts,source_minimum_clearance_field_mm=min(x['minimum_field_mm'] for x in clearance_receipts),original_mesh=orig,print_mesh=rr,stl_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),limitations='Nominal printed floor is 1 mm; numerical contour resolution and real printer/mouse tolerances are not physical measurements. Source glTF sample measures 134.93 mm long vs nominal product dimensions published elsewhere; never force fit. This is an external swept envelope, not a full conformal exact solid boolean. Check slicer support needs and keep cavity surfaces smooth.')
(P/'G602-Cradle-R03-actual.json').write_text(json.dumps(summary,indent=2))
np.savez_compressed(P/'preview-shape.npz',qg=qg,tg=tg,xg=xg,data=d,offset=zoff,lean=args.lean,depth=dep)
