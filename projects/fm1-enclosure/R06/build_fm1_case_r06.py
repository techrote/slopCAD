"""FM1 R06; user-specified R03 revision. All dimensions millimetres."""
import argparse, math, json
from pathlib import Path
import cadquery as cq
from cadquery import exporters
P=argparse.ArgumentParser()
P.add_argument('--out',default='out_r06')
P.add_argument('--body-width',type=float,default=161.5)
P.add_argument('--body-depth',type=float,default=96.5)
P.add_argument('--body-thickness',type=float,default=18.4)
P.add_argument('--port-left',type=float,default=-56.0)
P.add_argument('--port-right',type=float,default=2.5)
P.add_argument('--port-bottom',type=float,default=3.4)
P.add_argument('--port-top',type=float,default=16.0)
A=P.parse_args(); out=Path(A.out);out.mkdir(parents=True,exist_ok=True)
W,D,T=A.body_width,A.body_depth,A.body_thickness
BASE=-3.3; C=.45; PANEL=.25; LIP=1.6; BEVEL=.6
TOP=T+PANEL+LIP; SEAM=T-6.1
CW=W+2*C; CD=D+2*C; CR=8.0
FW=W-2*(1.55+3); FD=D-2*(1.55+3); FR=7.5
RW=W-18; RD=D-18; RR=5
OW=W+31; OD=D+29.5; R=12; X=OW/2; Y=OD/2
SHADOW=.6; CORNER_BORE=3.2; HOLE_EDGE=.6
HEAD=4.1;SHANK=2.25;CSK=HEAD-SHANK
BOLT_L=16; TIP=TOP-BOLT_L
PITCH=.7; CORE=1.7; MAJOR=2.08
THREAD_END=TIP-1.9; THREAD_START=TIP-.6
THREAD_LENGTH=10.35
BOLT_OFFSET=8; CORNER_PAIR_OFFSET=12
BX=X-BOLT_OFFSET; BY=Y-BOLT_OFFSET
bolt_pts=[(sx*BX,sy*(Y-R-CORNER_PAIR_OFFSET)) for sx in (-1,1) for sy in (-1,1)]
bolt_pts += [(sx*(X-R-CORNER_PAIR_OFFSET),sy*BY) for sx in (-1,1) for sy in (-1,1)]
bolt_pts += [(-BX,0),(BX,0),(0,-BY)]
corner_pts=[(sx*(X-R),sy*(Y-R)) for sx in (-1,1) for sy in (-1,1)]
assert len(bolt_pts)==11
def rounded(w,d,r,z,h):
    return cq.Workplane('XY',origin=(0,0,z)).rect(w,d).extrude(h).edges('|Z').fillet(r).val()
def wire(w,d,r,z):
    return cq.Workplane(obj=rounded(w,d,r,z,.08)).faces('<Z').wires().val()
def loft(wires):
    return cq.Solid.makeLoft(wires,ruled=True)
def roundloft(profiles):
    return loft([wire(*p) for p in profiles])
def cyl(r,z0,z1,x,y):
    return cq.Solid.makeCylinder(r,z1-z0,cq.Vector(x,y,z0))
def cone(r0,r1,z,h,x,y):
    return cq.Solid.makeCone(r0,r1,h,cq.Vector(x,y,z))
def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def outer(z,h):
    return rounded(OW,OD,R,z,h)
def chamfer_face(shape,selector,r):
    return cq.Workplane(obj=shape).faces(selector).edges().chamfer(r).val()
# Exact 0.6mm bevel on both outside mating-face edges; no change to plane/fit.
rear=outer(BASE,SEAM-SHADOW-BASE)
rear=rear.fuse(roundloft([(OW,OD,R,SEAM-SHADOW),(OW-2*SHADOW,OD-2*SHADOW,R-SHADOW,SEAM)]))
rear=rear.cut(rounded(RW,RD,RR,BASE-.1,SEAM-BASE+.2))
# 3 mm round on inner floor/wall transition, made by rounding the cavity tool's bottom perimeter.
cavity=rounded(CW,CD,CR,0,SEAM+.1)
cavity=cq.Workplane(obj=cavity).faces('<Z').edges().fillet(3.0).val()
assert cavity.isValid() and len(cavity.Solids())==1
rear=rear.cut(cavity)
rear=chamfer_face(rear,'<Z',.9)
tongue=rounded(CW+4.2,CD+4.2,CR+2.1,SEAM-.025,3.025).cut(rounded(CW,CD,CR,SEAM-.05,3.1))
rear=rear.fuse(tongue)
# Chamfer the inner device-facing upper edge of the tongue, easing entry by 0.6 mm.
# Only the pocket side is relieved; the external interlock dimensions are unchanged.
rear=rear.cut(roundloft([(CW,CD,CR,SEAM+3-.6),
                          (CW+2*.65,CD+2*.65,CR+.65,SEAM+3+.05)]))
front=outer(SEAM+SHADOW,TOP-SEAM-SHADOW)
front=front.fuse(roundloft([(OW-2*SHADOW,OD-2*SHADOW,R-SHADOW,SEAM),(OW,OD,R,SEAM+SHADOW)]))
front=chamfer_face(front,'>Z',1.0)
front=front.cut(rounded(FW,FD,FR,SEAM-.1,TOP-SEAM+.2))
# Cavity and matching groove. Aperture cuts lip inward 3 mm each side.
front=front.cut(rounded(CW,CD,CR,SEAM-.1,T+PANEL-SEAM+.1))
front=front.cut(roundloft([(FW,FD,FR,TOP-BEVEL),
                           (FW+2*(BEVEL+.05),FD+2*(BEVEL+.05),FR+BEVEL+.05,TOP+.05)]))
front=front.cut(rounded(CW+4.7,CD+4.7,CR+2.35,SEAM-.1,3.35))
# Eight positive locating keys between existing fasteners, on the flat seating flange.
# Six full-size and two asymmetric back-side keys clear the connector relief.
KEY_H=1.5; KEY_CLEAR=.25; KEY_DEPTH_CLEAR=.25; KEY_TIP=.30
keys=[(sx*(X-7.4),sy*(Y-R-CORNER_PAIR_OFFSET)/2,3.8,17.0) for sx in (-1,1) for sy in (-1,1)]
keys += [(sx*(X-R-CORNER_PAIR_OFFSET)/2,-Y+6.5,22.0,3.8) for sx in (-1,1)]
keys += [(30.0,Y-6.5,20.0,3.8),(-64.2,Y-6.5,8.0,3.8)]
for x,y,kw,kd in keys:
    key=roundloft([(kw,kd,.7,SEAM-.04),(kw,kd,.7,SEAM+KEY_H-KEY_TIP),
                   (kw-2*KEY_TIP,kd-2*KEY_TIP,.4,SEAM+KEY_H)]).translate((x,y,0))
    before=rear.Volume();rear=rear.fuse(key)
    assert rear.Volume()-before>10 and len(rear.Solids())==1,(x,y)
    pocket=rounded(kw+2*KEY_CLEAR,kd+2*KEY_CLEAR,.7+KEY_CLEAR,SEAM-.10,KEY_H+KEY_DEPTH_CLEAR+.10).translate((x,y,0))
    before=front.Volume();front=front.cut(pocket)
    assert before-front.Volume()>10,(x,y)
# Rear connector relief: estimated from official straight rear photograph.
# Close-fitting rounded aperture with small print clearance, no giant open slot.
pl,pr,pb,pt=A.port_left,A.port_right,A.port_bottom,A.port_top
# XZ plane normal -Y; extrude from exterior toward device.
port=cq.Workplane('XZ',origin=((pl+pr)/2,Y+1,(pb+pt)/2)).rect(pr-pl,pt-pb).extrude(Y-D/2+2.2).edges('|Y').fillet(2.0).val()
# The rear slot has no thin bridge over its port mouth: keep the rounded bottom
# geometry but make its upper part an open rectangular notch through the tongue.
open_top=box(pl,pr,D/2-2.2,Y+1,max(pb+.1,pt-3),max(pt,SEAM+3)+2)
rear=rear.cut(port.fuse(open_top));front=front.cut(port)
# Recessed side panels. Outline 3mm inward from tangent/corner boundaries,
# and from the end of the 0.9mm bottom bevel / 0.6mm seam shadow.
# 60deg chamfer measured from outside face; depth 3.5mm, taper 2.02mm.
DEPTH=3.5; ANGLE=60; OFFSET=3.0
PANEL_ZMIN=BASE+.9+OFFSET; PANEL_ZMAX=SEAM-SHADOW-OFFSET
def panel_wire(side,s,zlo,zhi,half,corner=1.2):
    # chamfered profile corners along flat side face; symmetrical geometry.
    coords=[(-half+corner,zlo),(half-corner,zlo),(half,zlo+corner),(half,zhi-corner),(half-corner,zhi),(-half+corner,zhi),(-half,zhi-corner),(-half,zlo+corner)]
    v=[]
    for u,z in coords:
        if side=='left':v.append(cq.Vector(-X+s,u,z))
        elif side=='right':v.append(cq.Vector(X-s,u,z))
        else:v.append(cq.Vector(u,-Y+s,z))
    return cq.Wire.makePolygon(v+[v[0]])
for side,half in [('left',Y-R-OFFSET),('right',Y-R-OFFSET),('lower',X-R-OFFSET)]:
    inset=DEPTH/math.tan(math.radians(ANGLE))
    tool=loft([panel_wire(side,-.05,PANEL_ZMIN-.05/math.tan(math.radians(ANGLE)),PANEL_ZMAX+.05/math.tan(math.radians(ANGLE)),half+.05/math.tan(math.radians(ANGLE))),
               panel_wire(side,DEPTH,PANEL_ZMIN+inset,PANEL_ZMAX-inset,half-inset)])
    v=rear.Volume();rear=rear.cut(tool);assert v-rear.Volume()>100,(side,v-rear.Volume())
# Real blind thread, 60-degree helical flanks.
helix=cq.Wire.makeHelix(PITCH,THREAD_LENGTH,1.8)
profile=cq.Workplane('XZ').polyline([(1.6,-.29),(MAJOR,-.055),(MAJOR,.055),(1.6,.29)]).close()
thread=profile.sweep(cq.Workplane(obj=helix),isFrenet=True).val()
assert thread.isValid()
# Build one watertight drill + helical flank cutter; separate coincident cuts can silently lose the helix in OCCT.
drill=cyl(CORE,THREAD_END,SEAM+3.2,0,0)
thread_tool=drill.fuse(thread.translate((0,0,THREAD_START))).clean()
assert thread_tool.isValid() and len(thread_tool.Solids())==1 and thread_tool.Volume()-drill.Volume()>15
# Four corner-centre through holes, with chamfers on both exposed and mating ends.
for x,y in corner_pts:
    front=front.cut(cyl(CORNER_BORE,SEAM-.1,TOP+.1,x,y))
    rear=rear.cut(cyl(CORNER_BORE,BASE-.1,SEAM+3.1,x,y))
    front=front.cut(cone(CORNER_BORE+HOLE_EDGE,CORNER_BORE,SEAM,HOLE_EDGE,x,y))
    front=front.cut(cone(CORNER_BORE,CORNER_BORE+HOLE_EDGE,TOP-HOLE_EDGE,HOLE_EDGE,x,y))
    rear=rear.cut(cone(CORNER_BORE+HOLE_EDGE,CORNER_BORE,BASE,HOLE_EDGE,x,y))
    rear=rear.cut(cone(CORNER_BORE,CORNER_BORE+HOLE_EDGE,SEAM-HOLE_EDGE,HOLE_EDGE,x,y))
for x,y in bolt_pts:
    front=front.cut(cyl(SHANK,SEAM-.1,TOP+.1,x,y))
    front=front.cut(cone(SHANK,HEAD,TOP-CSK,CSK,x,y))
    before=rear.Volume()
    rear=rear.cut(thread_tool.translate((x,y,0)),tol=.0001)
    assert before-rear.Volume()>85,(x,y,before-rear.Volume())
    rear=rear.cut(cone(CORE,2.18,SEAM-.48,.48,x,y))
    print('thread',x,y,flush=True)
front=front.clean();rear=rear.clean()
# Validate geometry before export.
assert front.isValid() and len(front.Solids())==1
assert rear.isValid() and len(rear.Solids())==1
# Representative underside taper: 18.4 - previously measured ridge thickness 15.8 = 2.6 mm.
# Lateral setback is not measured; a 3 mm representative model clears the requested floor fillet.
TAPER_H=T-15.8; TAPER_SETBACK=3.0
device=roundloft([(W-2*TAPER_SETBACK,D-2*TAPER_SETBACK,CR-TAPER_SETBACK,0),(W,D,CR,TAPER_H)]).fuse(rounded(W,D,CR,TAPER_H,T-TAPER_H)).clean()
untapered_device=rounded(W,D,8,0,T)
untapered_collision=rear.intersect(untapered_device).Volume()
overlap=front.intersect(rear).Volume()
collision=front.intersect(device).Volume()+rear.intersect(device).Volume()
assert overlap<.001 and collision<.001,(overlap,collision)
# Check real printed thread wall across the complete depth around each bolt.
# Conservative distance to panel bottom: 8-3.5-2.08=2.42mm.
assert BOLT_OFFSET-DEPTH-MAJOR>=2
minimum_web=BOLT_OFFSET-DEPTH-MAJOR
rp=rear.translate((0,0,-BASE))
fp=front.rotate((0,0,0),(1,0,0),180).translate((0,0,TOP))
for s,n in [(fp,'front'),(rp,'rear')]:
    exporters.export(s,str(out/f'FM1-R06-{n}.step'))
    exporters.export(s,str(out/f'FM1-R06-{n}.stl'),tolerance=.075,angularTolerance=.12)
asm=cq.Assembly(name='FM1-R06')
asm.add(rear,name='rear_frame',color=cq.Color(.22,.25,.27));asm.add(front,name='front_bezel',color=cq.Color(.43,.48,.50))
asm.save(str(out/'FM1-R06-assembly.step'))
g=box(X-40,X+2,Y-40,Y+2,BASE-.1,TOP+.1)
gf=front.intersect(g).clean();gr=rear.intersect(g).clean()
for s,n in [(gf.rotate((0,0,0),(1,0,0),180).translate((0,0,TOP)),'front'),(gr.translate((0,0,-BASE)),'rear')]:
    assert s.isValid() and len(s.Solids())==1
    exporters.export(s,str(out/f'FM1-R06-corner-gauge-{n}.step'))
report={'body_mm':[W,D,T],'rear_floor_fillet_mm':3.0,'device_facing_entry_chamfer_mm':0.6,'assumed_taper_setback_per_side_mm':TAPER_SETBACK,'inferred_taper_height_mm':TAPER_H,'minimum_nominal_taper_setback_mm':3.0-C,'front_extension_beyond_R05_mm':1.5,'keys_mm':keys,'key_height_mm':KEY_H,'key_clearance_per_side_mm':KEY_CLEAR,'key_depth_clearance_mm':KEY_DEPTH_CLEAR,'rear_port_open_notch':True,'untapered_box_collision_mm3':untapered_collision,'outside_mm':[OW,OD,TOP-BASE],'base_z':BASE,'top_z':TOP,'seam_z':SEAM,'front_aperture_mm':[FW,FD],'rear_aperture_mm':[RW,RD],'rear_cavity_radius_mm':CR,'rear_aperture_radius_mm':RR,'front_bezel_thickness_mm':LIP,'face_chamfer_mm':BEVEL,'shadow_line_chamfer_each_mm':SHADOW,'corner_hole_centres_mm':corner_pts,'corner_hole_mm':2*CORNER_BORE,'corner_hole_chamfer_mm':HOLE_EDGE,'bolt_centres_mm':bolt_pts,'m4_thread_pitch_mm':PITCH,'thread_minor_diameter_mm':CORE*2,'thread_major_diameter_mm':MAJOR*2,'bolt_length_mm':BOLT_L,'bolt_tip_clearance_mm':TIP-THREAD_END,'nominal_thread_engagement_mm':SEAM-TIP,'head_seat_diameter_mm':2*HEAD,'through_diameter_mm':2*SHANK,'panel_depth_mm':DEPTH,'panel_edge_offset_mm':OFFSET,'panel_chamfer_deg_from_outer_face':ANGLE,'minimum_outer_thread_web_mm':minimum_web,'port_rectangle_mm':[pl,pr,pb,pt],'port_corner_radius_mm':2,'port_reference':'Estimated from official rear product image; verify actual relief and plug overmould. Port dimensions configurable.','taper_model_interference_mm3':collision,'inter_part_overlap_mm3':overlap}
(out/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
