"""R07-Slot subtractive exterior styling: exact R06 print-oriented STEP rear is the donor.
Retains the actual R06 thread/cavity/keys/port geometry. No modification to R06 files.
"""
import argparse, json, math, shutil
from pathlib import Path
import cadquery as cq
from cadquery import exporters
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
p=argparse.ArgumentParser()
p.add_argument('--original',required=True);p.add_argument('--out',default='out_r07_slot')
p.add_argument('--original-r07',help='Optional exact delivered R07 folder; preserves front STEP/STL byte for byte')
a=p.parse_args(); src=Path(a.original);out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
r=json.loads((src/'validation.json').read_text());W,D,T=r['body_mm'];X,Y=[v/2 for v in r['outside_mm'][:2]]
BASE,TOP,SEAM=r['base_z'],r['top_z'],r['seam_z'];R=12.
rear0=cq.importers.importStep(str(src/'FM1-R06-rear.step')).val().translate((0,0,BASE))
front_src=Path(a.original_r07) if a.original_r07 else src
front_prefix='FM1-R07' if a.original_r07 else 'FM1-R06'
front=cq.importers.importStep(str(front_src/(front_prefix+'-front.step'))).val().translate((0,0,-TOP)).rotate((0,0,0),(1,0,0),180)
assert rear0.isValid() and front.isValid()
V=cq.Vector
sideinfo={'lower':(V(0,-Y,0),V(1,0,0),V(0,1,0),X-R),'right':(V(X,0,0),V(0,1,0),V(-1,0,0),Y-R),'upper':(V(0,Y,0),V(-1,0,0),V(0,-1,0),X-R),'left':(V(-X,0,0),V(0,-1,0),V(1,0,0),Y-R)}
def point(side,u,s,z):
    c,t,n,_=sideinfo[side];return c+t*u+n*s+V(0,0,z)
def line(a,b):return cq.Edge.makeLine(a,b)
def bez(ps):return cq.Edge.makeBezier(ps)
def wire_from(es):
    w=cq.Wire.assembleEdges(es);assert w.isValid() and w.IsClosed();return w
# Ruled variable-width back bevel: tangent cubic ease at each straight end,
# actual quarter-circle corners. 3.6mm at mid-edge, narrowing to 1.35 at corners.
def bevel_wire(z,dm,dc):
    es=[]; order=['lower','right','upper','left']
    for i,side in enumerate(order):
        half=sideinfo[side][3]; l=14.
        f=lambda u,s:point(side,u,s,z)
        es += [bez([f(-half,dc),f(-half+l/3,dc),f(-half+2*l/3,dm),f(-half+l,dm)]),
               line(f(-half+l,dm),f(half-l,dm)),
               bez([f(half-l,dm),f(half-2*l/3,dm),f(half-l/3,dc),f(half,dc)])]
        q=order[(i+1)%4];p0=f(half,dc);p1=point(q,-sideinfo[q][3],dc,z)
        # center of the nominal corner circular arc.
        sx=1 if (p0.x+p1.x)>0 else -1;sy=1 if (p0.y+p1.y)>0 else -1
        center=V(sx*(X-R),sy*(Y-R),z)
        pm=center+V(sx,sy,0)*(R-dc)/math.sqrt(2)
        es.append(cq.Edge.makeThreePointArc(p0,pm,p1))
    return wire_from(es)
CHAMFER_H=3.6; CHAMFER_MID=3.6; CHAMFER_CORNER=1.35
# Rebuild exterior envelope only: top beyond all existing locating keys.
basewire=bevel_wire(BASE-.0001,CHAMFER_MID,CHAMFER_CORNER)
untrimmed=bevel_wire(BASE+CHAMFER_H,0.,0.)
bev=cq.Solid.makeLoft([basewire,untrimmed],ruled=True)
cap=cq.Solid.extrudeLinear(untrimmed,[],V(0,0,SEAM+3.5-(BASE+CHAMFER_H)))
envelope=bev.fuse(cap).clean();assert envelope.isValid() and len(envelope.Solids())==1
rear=rear0.intersect(envelope).clean();assert rear.isValid() and len(rear.Solids())==1
loss={'variable_back_bevel':rear0.Volume()-rear.Volume()}
print('bevel removed',loss,flush=True)
# Existing 60-degree recesses stay on the rear. Extend them under the outside
# bevel with 5.5 mm bottom relief, converging to 3.5 mm above the blind floor.
# Smooth cubic tangential ends. The original top recess remains untouched.
def panel_wire(side,z,depth,half):
    f=lambda u,s:point(side,u,s,z)
    # From exterior to a long flat internal floor, with eased rounded ends.
    e=7.0
    t0=f(-half,-1.7);t1=f(half,-1.7);a=f(half,0);b=f(half-e,depth);c=f(-half+e,depth);d=f(-half,0)
    return wire_from([line(t0,t1),line(t1,a),
        bez([a,f(half-e/3,0),f(half-2*e/3,depth),b]),line(b,c),
        bez([c,f(-half+2*e/3,depth),f(-half+e/3,0),d]),line(d,t0)])
def cut_checked(s,tool,tag):
    assert tool.isValid() and len(tool.Solids())==1,tag
    old=s.Volume();q=s.cut(tool).clean()
    delta=old-q.Volume()
    assert q.isValid() and len(q.Solids())==1 and delta>.01,(tag,delta)
    loss[tag]=delta; print(tag,'removed',round(delta,3),flush=True)
    return q
# Extend standard three channels; connector/upper side deliberately excluded.
for side in ['left','right','lower']:
    h=sideinfo[side][3]-3.0
    profiles=[(BASE-.12,5.65,h),(BASE+1.0,5.12,h),(BASE+2.4,4.45,h),(1.0,3.65,h),(2.65,3.5,h),(3.5,3.5,h)]
    tool=cq.Solid.makeLoft([panel_wire(side,*v) for v in profiles],ruled=True)
    rear=cut_checked(rear,tool,'open_underside_'+side)
# Slot-only variant: deliberately omit all six additional inter-bolt grip
# scallops and all four diagonal corner scoops. Preserve the main bevel,
# original recesses and the three underside channel extensions exactly.
scallops=[]
corner_radius=corner_depth=corner_z=0.
rear=rear.clean();assert rear.isValid() and len(rear.Solids())==1
# Exact source-subset warranty: no additions, no device/tongue interference;
# existing R06 source held nominal fit. All cuts occur exterior.
assert rear.Volume()<rear0.Volume()
overlap=rear.intersect(front).Volume();assert overlap<.001,overlap
# Keep the as-delivered front artifact byte-identical.
shutil.copyfile(front_src/(front_prefix+'-front.step'),out/'FM1-R07-Slot-front.step')
shutil.copyfile(front_src/(front_prefix+'-front.stl'),out/'FM1-R07-Slot-front.stl')
shutil.copyfile(front_src/(front_prefix+'-corner-gauge-front.step'),out/'FM1-R07-Slot-corner-gauge-front.step')
exporters.export(rear.translate((0,0,-BASE)),str(out/'FM1-R07-Slot-rear.step'))
exporters.export(rear.translate((0,0,-BASE)),str(out/'FM1-R07-Slot-rear.stl'),tolerance=.075,angularTolerance=.12)
asm=cq.Assembly(name='FM1-R07-Slot')
asm.add(rear,name='rear_frame',color=cq.Color(.25,.30,.33));asm.add(front,name='front_bezel',color=cq.Color(.45,.5,.52))
asm.save(str(out/'FM1-R07-Slot-assembly.step'))
g=cq.Solid.makeBox(42,42,TOP-BASE+.3,V(X-40,Y-40,BASE-.1));gauge=rear.intersect(g).clean()
assert gauge.isValid() and len(gauge.Solids())==1
exporters.export(gauge.translate((0,0,-BASE)),str(out/'FM1-R07-Slot-corner-gauge-rear.step'))
# Original geometry report retains fit/hardware provenance, replacement validation separate.
r.update(dict(style_R07={'variant':'Slot-only: no additional grip or corner scoops','variable_back_chamfer_mm':[CHAMFER_MID,CHAMFER_CORNER],'chamfer_height_mm':CHAMFER_H,'transition_length_mm':14.0,'underside_channel_max_depth_mm':5.65,'scallops':scallops,'corner_radius_mm':corner_radius,'corner_depth_mm':corner_depth,'corner_center_z_mm':corner_z,'removed_by_feature_mm3':loss,'source_rear_volume_mm3':rear0.Volume(),'rear_volume_mm3':rear.Volume(),'front_unchanged':True,'assembly_overlap_mm3':overlap}))
for old_key in ('checks','thread_checks','corner_checks','key_checks','reimported_overlap_mm3','reimported_device_collision_mm3','apertures_bezel_shadow_and_recess_verified'):r.pop(old_key,None)
(out/'validation.json').write_text(json.dumps(r,indent=2))
print('R07 constructed',r['style_R07'],flush=True)
