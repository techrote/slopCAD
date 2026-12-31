import math,json,sys
from pathlib import Path
import cadquery as cq
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
out=Path(sys.argv[1] if len(sys.argv)>1 else 'out_r07_slot')
r=json.loads((out/'validation.json').read_text())
W,D,T=r['body_mm']; X,Y=[i/2 for i in r['outside_mm'][:2]]
BASE,TOP,SEAM=r['base_z'],r['top_z'],r['seam_z']
shapes={}; checks={}
for n,count in [('front',1),('rear',1),('assembly',2),('corner-gauge-front',1),('corner-gauge-rear',1)]:
    v=cq.importers.importStep(str(out/('FM1-R07-Slot-'+n+'.step'))).val()
    assert v.isValid() and len(v.Solids())==count,(n,len(v.Solids()))
    b=v.BoundingBox();checks[n]={'solids':count,'dimensions_mm':[round(b.xlen,4),round(b.ylen,4),round(b.zlen,4)],'volume_mm3':round(v.Volume(),2)}
    shapes[n]=v
    print(n,checks[n],flush=True)
front=shapes['front'].translate((0,0,-TOP)).rotate((0,0,0),(1,0,0),180)
rear=shapes['rear'].translate((0,0,BASE))
def classifier(s):
    c=BRepClass3d_SolidClassifier(); c.Load(s.Solids()[0].wrapped)
    def solid(x,y,z):
        c.Perform(gp_Pnt(x,y,z),1e-6);return c.State()==TopAbs_IN
    return solid
fs=classifier(front);rs=classifier(rear)
def wire(w,d,rad,z):
    q=cq.Workplane('XY',origin=(0,0,z)).rect(w,d).extrude(.08).edges('|Z').fillet(rad).val()
    return cq.Workplane(obj=q).faces('<Z').wires().val()
h=r['inferred_taper_height_mm']; t=r['assumed_taper_setback_per_side_mm']; device=cq.Solid.makeLoft([wire(W-2*t,D-2*t,8-t,0),wire(W,D,8,h)],ruled=True).fuse(cq.Workplane('XY',origin=(0,0,h)).rect(W,D).extrude(T-h).edges('|Z').fillet(8).val()).clean()
overlap=front.intersect(rear).Volume()
collision=front.intersect(device).Volume()+rear.intersect(device).Volume()
assert overlap<.001 and collision<.001,(overlap,collision)
thread_checks=[];corner_checks=[]
for x,y in r['bolt_centres_mm']:
    # Actual alternating flanks over pitch, and continuous blind bottom.
    s=[rs(x+1.8,y,SEAM-7+z*.1) for z in range(7)]
    assert any(s) and not all(s),(x,y,s)
    assert not rs(x,y,SEAM-7)
    assert rs(x,y,BASE+1.5)
    # Orient outward in the direction of the nearest straight wall.
    dx,dy=((1 if x>0 else -1),0) if abs(x)>X-9 else (0,(1 if y>0 else -1))
    assert not fs(x+dx*4.03,y+dy*4.03,TOP-.025),(x,y,'seat inner')
    assert fs(x+dx*4.3,y+dy*4.3,TOP-.025),(x,y,'seat outer')
    # Side recess bottom wall still exists from major flank + 0.1 through 2mm web.
    # This also proves the three recessed-face central fastener bosses are intact.
    for z in [2.9,4.5,6.0,7.5,9.0,10.0]:
        for shift in [2.18,3.18,4.08]:
            assert rs(x+dx*shift,y+dy*shift,z),(x,y,shift,z)
    thread_checks.append({'centre':[x,y],'alternating_flanks':s,'blind':True,'countersink':True,'sampled_outer_web_mm':2.0})
    print('bolt verified',x,y,s,flush=True)
for x,y in r['corner_hole_centres_mm']:
    for solid,zs in [(rs,[BASE+.01,BASE+.8,0,SEAM-1,SEAM-.01]),(fs,[SEAM+.01,SEAM+.8,TOP-1,TOP-.01])]:
        for z in zs:
            assert not solid(x,y,z) and not solid(x+3.1,y,z),(x,y,z)
    for solid,z in [(rs,BASE+.02),(fs,TOP-.02)]:
        assert not solid(x+3.7,y,z) and solid(x+3.9,y,z),(x,y,z,'chamfer')
    assert rs(x+3.3,y,BASE+1) and fs(x+3.3,y,TOP-1)
    corner_checks.append({'centre':[x,y],'through':True,'chamfer':True})
# Verify aperture at mid planar sections, bevel and axial thickness.
fw,fd=r['front_aperture_mm'];rw,rd=r['rear_aperture_mm']
for solid,u,z in [(rs,rw/2,BASE+1.2),(fs,fw/2,TOP-.8)]:
    assert not solid(u-.1,0,z) and solid(u+.1,0,z)
for solid,u,z in [(rs,rd/2,BASE+1.2),(fs,fd/2,TOP-.8)]:
    assert not solid(0,u-.1,z) and solid(0,u+.1,z)
assert not fs(fw/2+.4,0,TOP-.03) and fs(fw/2+.7,0,TOP-.03)
assert not fs(fw/2+1,0,T+.15) and fs(fw/2+1,0,T+.35)
# Seam shadow line stays intact at the central fastener land.
assert not fs(X-.15,0,SEAM+.03) and fs(X-.7,0,SEAM+.03)
assert not rs(X-.15,0,SEAM-.03) and rs(X-.7,0,SEAM-.03)
assert fs(X-.15,0,SEAM+.8) and rs(X-.15,0,SEAM-.8)
# Side channel reaches the actual back face, deeper than the main bevel.
for sign in (-1,1):
    assert not rs(sign*(X-5.1),0,BASE+.05) and rs(sign*(X-6.0),0,BASE+.05),('side underside',sign)
assert not rs(0,-Y+5.1,BASE+.05) and rs(0,-Y+6.0,BASE+.05), 'lower underside'
# At unscalloped side fastener lands the original recessed mid-height is retained.
for sign in (-1,1):
    assert not rs(sign*(X-3.4),0,5.5) and rs(sign*(X-3.7),0,5.5),('mid land',sign)
# Verify that the omitted extra inter-bolt scallop locations remain
# intact beyond the original 3.5 mm recess. No side grip pockets remain.
for sign in (-1,1):
    for yy in (-19.5,19.5):
        assert rs(sign*(X-4.65),yy,5.5) and rs(sign*(X-5.35),yy,5.5),(sign,yy,'no scallop')
for xx in (-36.125,36.125):
    assert rs(xx,-Y+4.65,5.5) and rs(xx,-Y+5.35,5.5),(xx,'no lower scallop')
# The diagonal corner grip tools are absent; retain material around
# each through-hole at the same original control points.
for sx in (-1,1):
    for sy in (-1,1):
        c=(sx*(X-12),sy*(Y-12));z=4.1
        for rad in [7.8,9.0,11.5]:
            assert rs(c[0]+sx*rad/math.sqrt(2),c[1]+sy*rad/math.sqrt(2),z),(sx,sy,rad,'no corner scoop')
# Unchanneled rear edge confirms substantial main bevel outside port.
assert not rs(30,Y-3.15,BASE+.04) and rs(30,Y-3.85,BASE+.04), 'main back bevel'
# Port throat fully open at center, exterior wall above/below and on either side.
pl,pr,pb,pt=r['port_rectangle_mm'];cx=(pl+pr)/2
assert not rs(cx,Y-.3,(pb+SEAM)/2) and not fs(cx,Y-.3,(SEAM+pt)/2)
assert rs(pl-.5,Y-.3,8) and rs(pr+.5,Y-.3,8)
assert rs(cx,Y-.3,pb-.5) and fs(cx,Y-.3,pt+.5)
# Verify requested R07 inner radii and actual 3mm fillet cross-section.
cw,cd=W+.9,D+.9
assert rs(rw/2-.7,rd/2-.7,BASE+1.2) and not rs(rw/2-2,rd/2-2,BASE+1.2)
assert rs(cw/2-1,cd/2-1,5) and not rs(cw/2-3,cd/2-3,5)
assert rs(cw/2-1,10,.1) and not rs(cw/2-3.1,10,.1)
assert rs(cw/2-2.0,10,.1) and not rs(cw/2-2.5,10,.1)
assert not rs(cw/2-1,10,2.9)
# At chamfered entry the device-facing wall is relieved, lower tongue intact.
assert not rs(cw/2+.4,10,SEAM+2.95) and rs(cw/2+.4,10,SEAM+2.2)
# The rear opening is bridge-free through the tongue's top, while the front bezel remains intact.
for zz in [SEAM-.1,SEAM+.2,SEAM+1.5,SEAM+2.9]:
    assert not rs(cx,Y-.3,zz) and not rs(cx,cd/2+.6,zz),(zz,'rear port')
# True positive locating blocks and matching clearanced sockets.
kc=[]
for x,y,ww,dd in r['keys_mm']:
    assert rs(x,y,SEAM+.4) and rs(x,y,SEAM+1.2), (x,y,'male')
    assert not rs(x,y,SEAM+1.6) and not fs(x,y,SEAM+1.45), (x,y,'key fits')
    assert fs(x,y,SEAM+1.9), (x,y,'socket roof')
    assert not fs(x+ww/2+.12,y,SEAM+.7) and fs(x+ww/2+.4,y,SEAM+.7),(x,y,'socket clearance')
    kc.append({'centre_mm':[x,y],'size_mm':[ww,dd],'positive_socket_verified':True})
r.update({'key_checks':kc,'rear_bridge_removal_verified':True,'floor_fillet_and_entry_chamfer_verified':True,'checks':checks,'thread_checks':thread_checks,'corner_checks':corner_checks,'reimported_overlap_mm3':overlap,'reimported_device_collision_mm3':collision,'apertures_bezel_shadow_and_recess_verified':True,'style_geometry_verified':True})
(out/'validation.json').write_text(json.dumps(r,indent=2));print('R07 Slot-only exported STEP PASS',flush=True)
