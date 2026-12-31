"""Build IE3 Park V3 from the actual uploaded Microsoft Pro IntelliMouse STL.
Requires numpy, scipy, scikit-image, trimesh, matplotlib. Units mm.
Computes a rasterized lower envelope of the original triangle mesh in the
withdrawal coordinate system, then offsets its upward sweep by a 3-D
Euclidean distance transform. The dock is the implicit Boolean difference
between the exterior solid and that swept cutter. No proxy mouse geometry.
Run: python build_dock.py '/path/to/Microsoft Pro Intellimouse.stl'
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.ndimage import distance_transform_edt, map_coordinates, gaussian_filter
from skimage.measure import marching_cubes
import trimesh

RES=0.30
ANGLE=12.0
INSERT=65.4
SENSOR_SLOT_WIDTH=28.0
SENSOR_SLOT_BOTTOM=40.0
SENSOR_SLOT_T_MAX=7.0
CLEARANCE=1.2
GRID_ALLOWANCE=0.25 # compensates for sampled boundary, not shell differences
FLARE=3.0
FLARE_HEIGHT=8.0
WALL=4.2
BASE=6.0
MIN_MOUSE_Z=BASE+2.6
OUT=Path(__file__).resolve().parent
REF=Path(sys.argv[1]) if len(sys.argv)>1 else OUT/'Microsoft Pro Intellimouse.stl'

def save_mesh(field,axes,name,step=1):
    verts,faces,_,_=marching_cubes(field,0.0031,spacing=(RES,)*3,step_size=step,allow_degenerate=False)
    verts+=np.array([a[0] for a in axes])
    mesh=trimesh.Trimesh(vertices=verts,faces=faces,process=True)
    trimesh.repair.fix_normals(mesh)
    if name: mesh.export(OUT/name)
    return mesh

def signed(mask):
    # Half-cell correction: interface lies between adjacent sample centers.
    d=distance_transform_edt(~mask,sampling=RES).astype(np.float32)
    d-=distance_transform_edt(mask,sampling=RES).astype(np.float32)
    return d-np.sign(d)*(RES/2)

def lerp_field(field,coords,orig):
    return map_coordinates(field,[(p-o)/RES for p,o in zip(coords,orig)],order=1,mode='constant',cval=100.,prefilter=False)

def ramp(w): return FLARE*np.clip((w-(INSERT-FLARE_HEIGHT))/FLARE_HEIGHT,0,1)

def rounded_rectangle(x,y,cx,cy,hx,hy,r):
    a=np.abs(x-cx)-(hx-r);b=np.abs(y-cy)-(hy-r)
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r

m=trimesh.load(REF,force='mesh')
assert m.is_watertight and len(m.split())==1, 'Reference must be a single watertight mesh'
v=m.vertices.copy(); heel_y=v[:,1].max()
# local u: original X; v: shell height; w: from heel toward cable.
local=np.c_[v[:,0],v[:,2],heel_y-v[:,1]]
axes=[np.arange(-50,50+RES,RES),np.arange(-18,56+RES,RES),np.arange(-10,98+RES,RES)]
u,t,w=axes; origin=[a[0] for a in axes]
# Project every original triangle and compute the first intersection along +w.
# Its minimum over overlapping triangles is the exact piecewise-linear sweep
# entry surface at the XY grid nodes (before offset sampling).
height=np.full((len(u),len(t)),np.inf,dtype=np.float32)
for tri in local[m.faces]:
    p,q,r=tri
    x0=max(0,int(np.ceil((tri[:,0].min()-u[0])/RES-1e-7)));x1=min(len(u),int(np.floor((tri[:,0].max()-u[0])/RES+1e-7))+1)
    y0=max(0,int(np.ceil((tri[:,1].min()-t[0])/RES-1e-7)));y1=min(len(t),int(np.floor((tri[:,1].max()-t[0])/RES+1e-7))+1)
    if x1<=x0 or y1<=y0: continue
    a=q-p;b=r-p;den=a[0]*b[1]-a[1]*b[0]
    if abs(den)<1e-12: continue
    X=u[x0:x1,None]-p[0];Y=t[None,y0:y1]-p[1]
    k=(X*b[1]-Y*b[0])/den;l=(a[0]*Y-a[1]*X)/den
    ok=(k>=-1e-7)&(l>=-1e-7)&(k+l<=1+1e-7)
    z=np.where(ok,p[2]+k*a[2]+l*b[2],np.inf)
    np.minimum(height[x0:x1,y0:y1],z,out=height[x0:x1,y0:y1])
print('Projected actual mesh',flush=True)
raw= w[None,None,:]>=height[:,:,None]
sdf=signed(raw);del raw
print('Computed 3-D distance offset',flush=True)
cut=sdf-(CLEARANCE+GRID_ALLOWANCE+ramp(w)[None,None,:])
# The local exterior is the actual swept mouth outline, offset for walls.
# A constant section avoids difficult lower external overhangs.
wi=np.argmin(abs(w-INSERT)); mouth=cut[:,:,wi]<=0
outer2=signed(mouth)-WALL-0.15
# Convert to the chosen slight backward inclination. Base is horizontal.
a=np.deg2rad(ANGLE);c=np.cos(a);s=np.sin(a)
zoff=MIN_MOUSE_Z-np.min(local[:,1]*s+local[:,2]*c)

def to_world(p):
    return np.c_[p[:,0],p[:,1]*c-p[:,2]*s,p[:,1]*s+p[:,2]*c+zoff]
def to_local(x,y,z): return x,y*c+(z-zoff)*s,-y*s+(z-zoff)*c

# Derive base extents from actual outer mouth and its tilted extrusion down
# to base. Give the rear additional stability margin for the elevated mouse.
ix,iy=np.where(outer2<=0)
pu=u[ix];pt=t[iy];bottomw=(4-zoff-pt*s)/c
bottomy=pt*c-bottomw*s;topy=pt*c-INSERT*s
xmin=np.floor(pu.min()-2.5);xmax=np.ceil(pu.max()+2.5)
ymin=np.floor(min(topy.min()-6,bottomy.min()-3,-22));ymax=np.ceil(max(topy.max(),bottomy.max())+3)
cx=(xmin+xmax)/2;cy=(ymin+ymax)/2;hx=(xmax-xmin)/2;hy=(ymax-ymin)/2
world=[np.arange(xmin-3,xmax+3+RES,RES),np.arange(ymin-3,ymax+3+RES,RES),np.arange(-3,INSERT*c+zoff+max(pt)*s+4+RES,RES)]
X,Y=np.meshgrid(world[0],world[1],indexing='ij')
rect=rounded_rectangle(X,Y,cx,cy,hx,hy,8)
field=np.empty(tuple(map(len,world)),dtype=np.float32)
for k,z in enumerate(world[2]):
    U,T,W=to_local(X,Y,z)
    o=lerp_field(outer2,(U,T),origin[:2]);d=lerp_field(sdf,(U,T,W),origin)
    cavity=d-(CLEARANCE+GRID_ALLOWANCE+ramp(W))
    # Small outside lip chamfer; opening flare lies entirely inside the wall.
    outer=np.maximum.reduce([o+np.maximum(0,W-(INSERT-0.9)),W-INSERT,np.full_like(o,3.5-z)])
    base=np.maximum.reduce([rect+max(0,0.6-z,z-(BASE-1.4)),np.full_like(rect,-z),np.full_like(rect,z-BASE)])
    solid=np.minimum(outer,base)
    # Open-ended central underside relief, with semicircular lower end.
    # Retain full-height rear rails on both sides for resistance to tipping.
    radius=SENSOR_SLOT_WIDTH/2
    slot=np.maximum(np.hypot(U,np.minimum(W-(SENSOR_SLOT_BOTTOM+radius),0))-radius,T-SENSOR_SLOT_T_MAX)
    field[:,:,k]=np.maximum.reduce([solid,-cavity,-slot])
print('Completed swept implicit Boolean',flush=True)
# Retain full-resolution geometry.

raw_dock=save_mesh(field,world,None)
dock=raw_dock;dock.export(OUT/'IE3_Park_V3.stl');dock=trimesh.load(OUT/'IE3_Park_V3.stl',force='mesh')
print('Retained full-resolution dock',len(dock.faces),flush=True)
# Export the positive cutter, including clearance and entry flare, for reuse
# in any mesh-Boolean CAD system. Cap it well beyond the dock mouth.
# Coordinates match the dock world coordinate frame.
# Make a local finite cutter first, then rotate it into place.
cc=np.maximum(cut,w[None,None,:]-(INSERT+18))
cutter=save_mesh(cc,axes,None)
cutter.vertices=to_world(cutter.vertices);cutter.export(OUT/'IE3_Park_V3_swept_cutter.stl');cutter=trimesh.load(OUT/'IE3_Park_V3_swept_cutter.stl',force='mesh')
# Export transformed exact reference so users can inspect fit in slicer/CAD.
parked=m.copy();parked.vertices=to_world(local);trimesh.repair.fix_normals(parked);parked.export(OUT/'IE3_Park_V3_reference_parked.stl')
# Test dense actual surface samples over the full 0..67 mm insertion path.
# A nonnegative margin is a point within the negative cavity. Only points
# below the local lip and above the base can intersect the exterior.
samples=np.concatenate([local,local[m.faces].mean(axis=1), (local[m.faces[:,0]]+local[m.faces[:,1]])/2,(local[m.faces[:,1]]+local[m.faces[:,2]])/2,(local[m.faces[:,2]]+local[m.faces[:,0]])/2])
minmargin=999.;worst=None;violations=0;tested=0
for dz in np.arange(0,INSERT+2,1):
    shifted=samples.copy();shifted[:,2]+=dz
    use=shifted[:,2]<=INSERT+0.05
    if not use.any(): continue
    p=shifted[use];d=lerp_field(sdf,p.T,origin);margin=CLEARANCE+GRID_ALLOWANCE+ramp(p[:,2])-d
    j=np.argmin(margin);tested+=len(p);violations+=int(np.sum(margin<0))
    if margin[j]<minmargin: minmargin=float(margin[j]);worst=float(dz)
# Check the exported mesh against the pre-meshing scalar field at vertices
# and face barycentres. The independent extraction test above uses the actual
# reference triangles, sampled along the sweep direction.
check=np.concatenate([dock.vertices,dock.triangles_center]);residuals=[]
for i in range(0,len(check),100000):
    residuals.append(np.abs(lerp_field(field,check[i:i+100000].T,[a[0] for a in world])))
max_residual=float(np.max(np.concatenate(residuals)))
print('Export surface maximum field residual',max_residual,flush=True)
# Mesh topology and mass proxies.
meta=dict(reference_sha256=hashlib.sha256(REF.read_bytes()).hexdigest(),reference_dimensions_mm=m.extents.tolist(),reference_faces=len(m.faces),resolution_mm=RES,clearance_nominal_mm=CLEARANCE,grid_allowance_mm=GRID_ALLOWANCE,angle_deg=ANGLE,insertion_depth_mm=INSERT,sensor_slot_width_mm=SENSOR_SLOT_WIDTH,sensor_slot_bottom_mm=SENSOR_SLOT_BOTTOM,entry_flare_mm=FLARE,wall_offset_mm=WALL,base_mm=BASE,dock_dimensions_mm=dock.extents.tolist(),dock_volume_cm3=dock.volume/1000,dock_faces=len(dock.faces),raw_dock_faces=len(raw_dock.faces),export_surface_max_field_residual_mm=max_residual,dock_watertight=bool(dock.is_watertight),dock_winding_consistent=bool(dock.is_winding_consistent),dock_components=len(dock.split(only_watertight=False)),cutter_watertight=bool(cutter.is_watertight),surface_path_samples=tested,surface_path_sample_violations=violations,minimum_sampled_cavity_field_margin_mm=minmargin,worst_path_shift_mm=worst,parked_reference_centroid_world_mm=to_world(np.array([[m.center_mass[0],m.center_mass[2],heel_y-m.center_mass[1]]]))[0].tolist(),base_bounds_mm=[xmin,xmax,ymin,ymax])
(OUT/'IE3_Park_V3_validation.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2),flush=True)
# Render simplified mesh from the same scalar field (visualization only).
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
preview=save_mesh(field,world,None,step=3)
def draw(ax,items):
    allverts=[];allcolors=[]
    for mesh,color in items:
        verts=mesh.vertices[mesh.faces]; normals=mesh.face_normals
        light=np.array([-.4,.55,.75]);light/=np.linalg.norm(light)
        intens=.50+.50*np.maximum(normals@light,0)
        allverts.append(verts);allcolors.append(np.clip(np.asarray(color)[None,:]*intens[:,None],0,1))
    ax.add_collection3d(Poly3DCollection(np.concatenate(allverts),facecolors=np.concatenate(allcolors),edgecolors='none',linewidths=0,zsort='average'))
fig=plt.figure(figsize=(12,7),facecolor='#eef1f4')
for i in range(2):
    ax=fig.add_subplot(1,2,i+1,projection='3d',computed_zorder=False);ax.set_facecolor('#eef1f4')
    items=[(preview,(.20,.45,.49))]
    if i==1: items.append((parked,(.69,.73,.76)))
    draw(ax,items)
    zmax=float(dock.bounds[1,2])+4 if i==0 else float(parked.bounds[1,2])+5
    ax.set(xlim=(xmin-4,xmax+4),ylim=(ymin-4,ymax+4),zlim=(0,zmax))
    ax.set_box_aspect((xmax-xmin+8,ymax-ymin+8,zmax));ax.view_init(elev=30 if i==0 else 16,azim=48);ax.set_proj_type('ortho');ax.set_axis_off()
    ax.set_title('Swept cavity' if i==0 else 'Parked reference mesh',fontsize=15,pad=4,fontweight='bold')
fig.suptitle('IE3 PARK V3  /  SCAN-DERIVED DOCK',fontsize=18,fontweight='bold',y=.96);fig.text(.5,.05,'Actual supplied shell mesh • 12° lean • 65.4 mm engagement • flared entry • underside relief',ha='center',fontsize=12);fig.subplots_adjust(left=.015,right=.985,top=.88,bottom=.10,wspace=.02)
fig.savefig(OUT/'IE3_Park_V3_preview.png',dpi=160,facecolor=fig.get_facecolor());plt.close(fig)
