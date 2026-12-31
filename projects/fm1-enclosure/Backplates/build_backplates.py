"""Build 3 mm matching backplates from the actual print-oriented native STEP rear.
Derives the precise mating-face wire rather than guessing a nominal rounded rectangle.
"""
import argparse,hashlib,json,math
from pathlib import Path
import cadquery as cq
from cadquery import exporters
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
p=argparse.ArgumentParser()
p.add_argument('--rear',required=True,type=Path);p.add_argument('--validation',required=True,type=Path)
p.add_argument('--label',choices=['R07','R07-Slot'],required=True);p.add_argument('--out',required=True,type=Path)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
d=json.loads(a.validation.read_text())
T=3.;C=.6;V=cq.Vector
rear=cq.importers.importStep(str(a.rear)).val();assert rear.isValid() and len(rear.Solids())==1
faces=[f for f in rear.Faces() if f.geomType()=='PLANE' and abs(f.BoundingBox().zmin)<.01 and abs(f.BoundingBox().zmax)<.01]
assert len(faces)==1
seat=faces[0];outer=seat.outerWire()
# Unique biggest inner wire is the native rear aperture. Four other loops are
# the chamfer mouths of existing 6.4 mm corner holes, not the nominal bores.
inner=[w for w in seat.Wires() if not w.isSame(outer)]
assert len(inner)==5
window=max(inner,key=lambda w:cq.Face.makeFromWires(w).Area())
window_face=cq.Face.makeFromWires(window)
holes=d['corner_hole_centres_mm'];rad=d['corner_hole_mm']/2
assert len(holes)==4 and rad==3.2
def classifier(s):
 c=BRepClass3d_SolidClassifier();c.Load(s.Solids()[0].wrapped)
 def test(x,y,z):c.Perform(gp_Pnt(float(x),float(y),float(z)),1e-6);return c.State()==TopAbs_IN
 return test
def solid_area(f):return sum(x.Area() for x in f.Faces())
result={}
for kind in ('solid','window'):
 # Exact outer native face wire, optional exact window wire. Extrusion is
 # full-thickness across centre: not a spacer frame unless window requested.
 body=cq.Solid.extrudeLinear(outer,[window] if kind=='window' else [],V(0,0,T))
 assert body.isValid() and len(body.Solids())==1
 baseline=body.Volume()
 body=cq.Workplane(obj=body).faces('>Z or <Z').edges().chamfer(C).val()
 assert body.isValid() and len(body.Solids())==1
 bevel_removed=baseline-body.Volume()
 assert bevel_removed>100
 for x,y in holes:
  body=body.cut(cq.Solid.makeCylinder(rad,T+.2,V(x,y,-.1)))
  body=body.cut(cq.Solid.makeCone(rad+C,rad,C,V(x,y,0)))
  body=body.cut(cq.Solid.makeCone(rad,rad+C,C,V(x,y,T-C)))
 body=body.clean();assert body.isValid() and len(body.Solids())==1
 name=f'FM1-{a.label}-Backplate-{kind}'
 dst=a.out/(name+'.step');exporters.export(body,str(dst))
 # Reimport exact native CAD and test clearance in the functional coordinate:
 # print-oriented rear bottom=0; mating plate upper plane=0 (translate -3).
 check=cq.importers.importStep(str(dst)).val();assert check.isValid() and len(check.Solids())==1
 b=check.BoundingBox();assert abs(b.zlen-T)<.0001 and abs(b.zmin)<.0001
 s=classifier(check)
 assert s(0,0,1.5)==(kind=='solid')
 # Whole central rear aperture is covered by a continuous face in solid
 # option, with zero centre face material in window option.
 top=[f for f in check.Faces() if f.geomType()=='PLANE' and abs(f.BoundingBox().zmin-T)<.0001 and abs(f.BoundingBox().zmax-T)<.0001]
 assert len(top)==1
 top=top[0].translate((0,0,-T))
 common_window=solid_area(top.intersect(window_face))
 wa=window_face.Area()
 assert (abs(common_window-wa)<.02 if kind=='solid' else common_window<.01),(kind,common_window,wa)
 contact_area=solid_area(top.intersect(seat));assert contact_area>1000
 # Rear/printer planar mating means no volumetric intersections, and top
 # coplanar common face has measurable area. Port starts above this plane.
 assembled=check.translate((0,0,-T))
 overlap=assembled.intersect(rear).Volume();assert overlap<.001
 port=d['port_rectangle_mm'];assert port[2]>d['base_z']
 for x,y in holes:
  for z in [.02,1.5,T-.02]:
   assert not s(x,y,z) and not s(x+3.1,y,z)
  for z in [.02,T-.02]:
   assert not s(x+3.7,y,z) and s(x+3.9,y,z)
  assert s(x+3.3,y,1.5)
 # Actual 0.6 mm exterior bevel at a straight upper-side point clear of port
 # and corners: section sample from the imported source exact outer wire.
 ymax=outer.BoundingBox().ymax
 # The maximum Y is at corners rather than center due to varying chamfer.
 # Derive a true flat segment at y>0 from a long line at the mating wire.
 lines=[e for e in outer.Edges() if e.geomType()=='LINE' and e.Center().y>0 and abs(e.startPoint().y-e.endPoint().y)<.001]
 e=max(lines,key=lambda e:e.Length()); c=e.Center()
 assert s(c.x,c.y-.1,1.5) and not s(c.x,c.y-.1,.03) and s(c.x,c.y-.7,.03)
 if kind=='window':
  # Window defined by exact original inner wire. Both outer and inner
  # edges receive 0.6 mm chamfers, so mid-section remains stock opening.
  wx=window.BoundingBox().xmax
  assert not s(wx-.1,0,1.5) and s(wx+.1,0,1.5)
  assert not s(wx+.4,0,.03) and s(wx+.7,0,.03)
 result[kind]={'file':dst.name,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),
 'dimensions_mm':[b.xlen,b.ylen,b.zlen],'solids':len(check.Solids()),'valid':check.isValid(),
 'volume_mm3':check.Volume(),'outer_and_optional_window_edge_chamfer_mm':C,
 'bevel_material_removed_mm3':bevel_removed,'mounting_holes_mm':2*rad,
 'hole_chamfer_each_mm':C,'mounting_centres_mm':holes,'rear_window_area_mm2':wa,
 'central_window_covered_area_mm2':common_window,'flat_rear_contact_area_mm2':contact_area,
 'rear_assembly_overlap_mm3':overlap,'mating_plane_mm':0,'port_relief_unmodified':True}
 print(a.label,kind,result[kind],flush=True)
(a.out/(f'FM1-{a.label}-Backplates-validation.json')).write_text(json.dumps(result,indent=2))
