"""Independent tests on exported STL and reimported STEP, not source solids.

Named layout envelopes are explicit assumptions to measure before use. Finite
section and withdrawal samples do not prove every wall or a continuous sweep.
Gravity seating includes coplanar bearing, a downward stop and a lifted negative.
"""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
import cadquery as cq
import numpy as np
from shapely.geometry import Polygon, Point
from fablib import require, load_mesh, section_polygons, planar_surface
from fab2lib import pose_shape, pose_matrix, exact_distance, bearing_witness, insertion_witness, horizontal_contact_area


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def box(x, y, z):
    require(x[1] > x[0] and y[1] > y[0] and z[1] > z[0], "Invalid witness box")
    return cq.Solid.makeBox(x[1]-x[0], y[1]-y[0], z[1]-z[0], cq.Vector(x[0],y[0],z[0]))


def cylinder(radius, length, origin, axis=(0,0,1)):
    return cq.Solid.makeCylinder(radius,length,cq.Vector(*origin),cq.Vector(*axis))


def hexagon(af,height,origin=(0,0,0),sign=1,axis="z"):
    r=af/math.sqrt(3)
    p=[(r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3)) for i in range(6)]
    s=cq.Workplane("XY").polyline(p).close().extrude(height).val()
    if axis=="y":s=s.rotate((0,0,0),(1,0,0),-90*sign)
    if axis=="x":s=s.rotate((0,0,0),(0,1,0),90*sign)
    return s.translate(origin)


def volume(shape):
    # A face-only intersection can have a misleading generic mass property.
    return sum(float(s.Volume()) for s in shape.Solids())


def overlap(a,b):
    return volume(a.intersect(b))


def fused(shapes):
    return shapes[0].fuse(*shapes[1:]).clean() if len(shapes)>1 else shapes[0]


def no_overlap(a,b,label):
    v=overlap(a,b)
    require(v<1e-6,f"{label}: interference {v:.6g} mm3")
    return {"intersection_mm3":v,"minimum_gap_mm":exact_distance(a,b)}


def posed_mesh(mesh,pose):
    copy=mesh.copy();copy.apply_transform(pose_matrix(pose));return copy


def intervals(mesh,point,axis):
    p=np.array(point,dtype=float);v=np.array(axis,dtype=float);v/=np.linalg.norm(v)
    reach=float(np.linalg.norm(mesh.extents)+np.linalg.norm(p-mesh.centroid)+30)
    start=p-v*reach
    hits=mesh.ray.intersects_location([start],[v],multiple_hits=True)[0]
    values=sorted(float(np.dot(h-p,v)) for h in hits)
    unique=[]
    for val in values:
        if not unique or val-unique[-1]>1e-5:unique.append(val)
    require(len(unique)%2==0,f"Odd exported mesh crossings at {point}: {unique}")
    return [(a,b) for a,b in zip(unique[::2],unique[1::2])]


def material(mesh,point,axis,minimum,label,expected=None):
    candidates=[(a,b) for a,b in intervals(mesh,point,axis) if a < -1e-5 and b > 1e-5]
    require(len(candidates)==1,f"{label}: probe is not inside one material interval")
    a,b=candidates[0];width=b-a
    require(width>=minimum-.02,f"{label}: material {width:.6g} < {minimum} mm")
    if expected is not None:require(abs(width-expected)<.025,f"{label}: {width} != {expected}")
    return {"label":label,"point_mm":point,"axis":axis,"material_mm":width,"minimum_mm":minimum}


def opening(mesh,point,axis,expected,label):
    spans=intervals(mesh,point,axis)
    require(all(not (a<-1e-5 and b>1e-5) for a,b in spans),f"{label}: declared opening is solid")
    left=[b for a,b in spans if b<=1e-5];right=[a for a,b in spans if a>=-1e-5]
    require(left and right,f"{label}: opening lacks both measured boundaries")
    width=min(right)-max(left)
    require(abs(width-expected)<.025,f"{label}: actual opening {width} != {expected}")
    return {"label":label,"point_mm":point,"axis":axis,"opening_mm":width,"expected_mm":expected}


def polygon_features(polygons,label):
    rows=[]
    for i,p in enumerate(polygons):
        require(p.is_valid and p.area>1e-9,f"{label}: invalid filled region")
        pts=list(p.minimum_rotated_rectangle.exterior.coords)
        short=min(math.dist(a,b) for a,b in zip(pts,pts[1:]))
        require(short>=1.3-.02,f"{label}: isolated face/section feature is only {short:.4f} mm")
        holes=[Polygon(r) for r in p.interiors]
        distances=[h.exterior.distance(p.exterior) for h in holes]
        distances.extend(a.exterior.distance(b.exterior) for k,a in enumerate(holes) for b in holes[k+1:])
        if distances:require(min(distances)>=1.3-.02,f"{label}: closed-feature ligament {min(distances):.4f} mm")
        rows.append({"region":i,"area_mm2":p.area,"isolated_region_short_span_mm":short,
                     "minimum_closed_feature_ligament_mm":min(distances) if distances else None})
    return rows


def mesh_sections(mesh,critical,name):
    lo,hi=mesh.bounds[:,2]
    levels={lo+.001,lo+.12,hi-.001}
    levels.update(np.arange(lo+.5,hi,.999).tolist())
    for z in critical:
        levels.update([float(z)-.001,float(z)+.001])
    rows=[]
    for z in sorted(z for z in levels if lo+1e-6<z<hi-1e-6):
        rows.append({"z_mm":z,"features":polygon_features(section_polygons(mesh,z),f"{name} section Z{z:.4f}")})
    exposed=[]
    for sign in (-1,1):
        mask=(np.abs(mesh.face_normals[:,2]-sign)<1e-6)&(np.ptp(mesh.triangles[:,:,2],axis=1)<2e-5)
        heights=sorted(set(np.round(mesh.triangles[mask,:,2].mean(axis=1),5)))
        for z in heights:
            p=planar_surface(mesh,float(z),sign)
            polygons=[p] if p.geom_type=="Polygon" else list(p.geoms)
            exposed.append({"z_mm":float(z),"normal_sign":sign,
                            "features":polygon_features(polygons,f"{name} exposed face Z{z:.5f}")})
    return {"status":"PASS","sections":rows,"exposed_horizontal_faces":exposed,
            "scope":"Finite transverse sections and every horizontal exposed face; closed-hole boundaries and isolated regions. Open notches, local floor and structural widths use named ray probes. Not a global thickness proof."}


# Helpers above independently operate on STL/STEP, adapted from Collection II.
from fab3lib import directional_stop_witness, opposed_planar_contact_area


def pose(z=0,x=0,y=0,rx=0,ry=0,rz=0):
    return {"translate_mm":[x,y,z],"rotate_xyz_deg":[rx,ry,rz]}


def local_rule(shape):
    return shape.rotate((0,0,0),(0,0,1),45)


def centre(p,s,m,rows):
    head=s["centre-head"];cap=pose_shape(s["rule-clamp"],rows["rule-clamp"]["metadata"]["assembly_poses"][0])
    plate=p["plate_thickness"];th=p["rule_thickness"];w=p["rule_width"]
    rule=local_rule(box([p["rule_start_s"],p["rule_start_s"]+p["rule_length"]],[0,w],[plate-th,plate]))
    fit=no_overlap(head,rule,"Configured rule in relieved head")
    clamp=no_overlap(cap,rule,"Rule clamp installed")
    no_overlap(head,cap,"Printed head and cap")
    seated=bearing_witness(head,rule,300)
    compressed=directional_stop_witness(rule,cap,[0,0,-1],minimum_contact_area_mm2=p["cap_length"]*w-.02)
    lm=posed_mesh(m["centre-head"],pose(rz=-45));cm=posed_mesh(m["rule-clamp"],pose(rz=-45))
    # This measurement comes from the exported rotated triangle mesh. The real
    # rule is seated to this positive-t datum; the open side is intentional.
    q=[p["clamp_s"],w/2,plate-th/2]
    spans=intervals(lm,q,[0,1,0]);rights=[q[1]+a for a,b in spans if a>=0]
    datum=min(rights);actual_edge_t=datum-w
    require(abs(actual_edge_t)<.02,"Measured rule working edge is displaced from the bisector")
    floor_intervals=intervals(lm,[p["clamp_s"],w/2,(plate-th)/2],[0,0,1])
    floor_top=max(b+(plate-th)/2 for a,b in floor_intervals if a<=0<=b)
    actual_working_z=floor_top+th
    require(abs(actual_working_z-plate)<.02,"Measured rule face misses stock end datum")
    probes=[opening(lm,q,[0,1,0],w+p["rule_side_allowance"],"Actual rule channel width"),
            material(lm,[p["clamp_s"],w/2,(plate-th)/2],[0,0,1],4,"Rule channel floor",plate-th),
            material(cm,[p["clamp_s"]+8,-p["clamp_bolt_offset"],3],[0,0,1],5,"Clamp structural thickness",p["cap_thickness"])]
    # Attached tips need an explicit exit-shape check, not just polygon width.
    topface=planar_surface(m["centre-head"],plate,1)
    from shapely.geometry import box as sbox
    exit_x=p["arm_inboard_width"]+p["rule_side_allowance"]*math.sqrt(2)+3
    exit_y=w*math.sqrt(2)+p["arm_inboard_width"]+3
    retained=topface.intersection(sbox(0,0,p["fence_length"]+1,p["fence_length"]+1))
    expected=sbox(exit_x,0,p["fence_length"],p["arm_inboard_width"]).union(sbox(0,exit_y,p["arm_inboard_width"],p["fence_length"]))
    exit_error=retained.symmetric_difference(expected).area
    require(exit_error<.01,"Centre arm channel exit reintroduces a tapered top land")
    probes.extend([material(m["centre-head"],[exit_x+.2,p["arm_inboard_width"]/2,plate-th/2],[0,1,0],9,"Squared horizontal exit combined solid span",p["arm_inboard_width"]+p["fence_thickness"]),
                   material(m["centre-head"],[p["arm_inboard_width"]/2,exit_y+.2,plate-th/2],[1,0,0],9,"Squared vertical exit combined solid span",p["arm_inboard_width"]+p["fence_thickness"])])
    hardware=[]
    for bt in (-p["clamp_bolt_offset"],w+p["clamp_bolt_offset"]):
        bx=p["clamp_s"]
        nut=hexagon(p["nut_af"],p["nut_thickness"],(bx,bt,plate+p["nut_backwall"]))
        nut=nut.cut(cylinder(p["bolt_diameter"]/2,p["nut_thickness"]+.2,(bx,bt,plate+p["nut_backwall"]-.1)))
        nut=local_rule(nut)
        bolt=fused([cylinder(p["bolt_diameter"]/2,p["bolt_length"],(bx,bt,0)),
                    cylinder(p["bolt_head_diameter"]/2,p["bolt_head_height"],(bx,bt,-p["bolt_head_height"]))])
        bolt=local_rule(bolt)
        no_overlap(head,bolt,"Centre screw in head");no_overlap(cap,bolt,"Centre screw in cap")
        no_overlap(nut,bolt,"Centre nut/shaft assumed envelopes")
        nut_bearing=bearing_witness(cap,nut,20)
        screw_bearing=directional_stop_witness(head,bolt,[0,0,1],minimum_contact_area_mm2=30)
        driver=local_rule(cylinder(p["bolt_head_diameter"]/2+1,25,(bx,bt,-p["bolt_head_height"]-25)))
        no_overlap(fused([head,cap,rule]),driver,"Centre underside driver access")
        probes.extend([opening(lm,[bx,bt,2],[0,1,0],p["bolt_diameter"]+p["bolt_clearance"],"Head bolt bore"),
                       opening(cm,[bx,bt,p["nut_backwall"]+1],[0,1,0],p["nut_pocket_af"],"Rule cap nut AF"),
                       material(cm,[bx,bt+p["bolt_diameter"]/2+p["bolt_clearance"]/2+.6,1],[0,0,1],2.5,"Nut backing",p["nut_backwall"])])
        hardware.append({"nut_backing":nut_bearing,"screw_head_bearing":screw_bearing,"driver_access_radius_mm":p["bolt_head_diameter"]/2+1})
    contacts=[];z0=plate+2;zh=p["fence_height"]-2
    fence_x=head.intersect(box([-p["fence_thickness"]-.1,.001],[8,p["fence_length"]],[z0,plate+p["fence_height"]]))
    fence_y=head.intersect(box([8,p["fence_length"]],[-p["fence_thickness"]-.1,.001],[z0,plate+p["fence_height"]]))
    # Independent STL plane selection. Exclude plate, channel and exterior.
    plane_rows=[]
    for axis in (0,1):
        cent=m["centre-head"].triangles_center;norm=m["centre-head"].face_normals
        mask=(norm[:,axis]>.999999)&(np.abs(cent[:,axis])<.03)&(cent[:,2]>z0)&(cent[:,1-axis]>8)
        require(mask.any(),"Missing exported centre-fence plane")
        n=np.average(norm[mask],axis=0,weights=m["centre-head"].area_faces[mask]);n/=np.linalg.norm(n)
        offset=float(np.average(cent[mask,axis],weights=m["centre-head"].area_faces[mask]))
        plane_rows.append({"axis":axis,"normal":n.tolist(),"offset_mm":offset})
    require(abs(np.dot(plane_rows[0]["normal"],plane_rows[1]["normal"]))<1e-7,"Exported fences are not perpendicular")
    for d in p["stock_diameters"]:
        r=d/2;cx=plane_rows[0]["offset_mm"]+r;cy=plane_rows[1]["offset_mm"]+r
        stock=cylinder(r,p["fence_height"],(cx,cy,plate))
        no_overlap(fused([head,cap,rule]),stock,"Stock and complete configured head")
        tangent_x=directional_stop_witness(fence_x,stock,[-1,0,0],contact_kind="tangent")
        tangent_y=directional_stop_witness(fence_y,stock,[0,-1,0],contact_kind="tangent")
        axis_t=(-cx+cy)/math.sqrt(2);error=abs(axis_t-actual_edge_t)
        require(error<.025,"Actual rule working edge misses stock centre axis")
        axis_s=(cx+cy)/math.sqrt(2)
        require(p["rule_start_s"]<axis_s-r and p["rule_start_s"]+p["rule_length"]>axis_s+r,"Rule cannot mark complete diameter")
        contacts.append({"stock_diameter_mm":d,"actual_stock_axis_xy_mm":[cx,cy],"fence_x_tangency":tangent_x,"fence_y_tangency":tangent_y,
                         "working_edge_to_axis_mm":error,"working_face_to_stock_end_mm":abs(actual_working_z-plate),
                         "stock_end_plane_mm":plate,"rule_working_edge_local_t_mm":actual_edge_t,
                         "withdrawal":insertion_witness(fused([head,cap,rule]),stock,distances=(0,.2,1,5,20))})
    return {"configured_rule_fit":fit,"rule_floor_bearing":seated,"cap_to_rule_bearing":compressed,
            "cap_release":insertion_witness(fused([head,rule]),cap,distances=(0,.2,.8,3,12)),
            "squared_exit_face_symmetric_difference_mm2":exit_error,"hardware":hardware,"actual_mesh_fence_planes":plane_rows,"stock_diameter_contacts":contacts,
            "named_mesh_probes":probes,
            "limits":"Display coordinates show fences upward; reverse complete clamped tool onto stock end for use. Tangent side contacts are lines, not bearing areas. Printed angle, rule straightness, marking width, friction and repeatability need physical checks."}


def mesh_plane(mesh,normal,label,selection=None):
    n=np.array(normal,dtype=float);n/=np.linalg.norm(n)
    mask=(mesh.face_normals@n)>.999999
    if selection is not None:mask &= selection(mesh.triangles_center)
    require(mask.any(),f"{label}: missing actual exported plane")
    offsets=mesh.triangles[mask]@n
    require(float(np.ptp(offsets))<.025,f"{label}: noncoplanar triangle group")
    measured=float(np.average(mesh.triangles_center[mask]@n,weights=mesh.area_faces[mask]))
    return {"label":label,"normal":n.tolist(),"offset_mm":measured,"maximum_plane_spread_mm":float(np.ptp(offsets)),"area_mm2":float(mesh.area_faces[mask].sum())}


def shaft_witness(radius,tip_length,marking_plane,top,cx,cy):
    cone=cq.Solid.makeCone(0,radius,tip_length,cq.Vector(cx,cy,marking_plane),cq.Vector(0,0,1))
    return cone.fuse(cylinder(radius,top-marking_plane-tip_length,(cx,cy,marking_plane+tip_length)))


def compass(p,s,m,rows):
    beam=box([p["beam_start_x"],p["beam_start_x"]+p["beam_length"]],[-p["beam_width"]/2,p["beam_width"]/2],
             [p["beam_floor"],p["beam_floor"]+p["beam_height"]])
    assembled=[];heads=[];checks=[];probes=[];points=[]
    for name,d,tip,x in [("pivot-head",p["pivot_diameter"],p["pivot_tip_length"],0),
                         ("pencil-head",p["pencil_diameter"],p["pencil_tip_length"],p["radius"])]:
        head=pose_shape(s[name],rows[name]["metadata"]["assembly_poses"][0]);heads.append(head)
        cap=pose_shape(s["beam-cap"],rows["beam-cap"]["metadata"]["assembly_poses"][len(checks)])
        assembled.extend([head,cap]);no_overlap(head,cap,"Beam cap compression gap")
        no_overlap(head,beam,"Measured beam in head");no_overlap(cap,beam,"Cap on measured beam")
        floor=bearing_witness(head,beam,p["head_length"]*p["beam_width"]-.02)
        compression=bearing_witness(beam,cap,p["head_length"]*p["beam_width"]-.02)
        gap=exact_distance(head,cap);require(abs(gap-p["clamp_gap"])<1e-6,"Cap bottoms on printed head instead of beam")
        # Tightening is geometric only: lower screw heads pull against the head;
        # top nuts bear on the cap. Reversing this hardware would not clamp.
        vertical=[]
        for yy in (-p["beam_bolt_y"],p["beam_bolt_y"]):
            cz=p["beam_floor"]+p["beam_height"]
            nut=hexagon(p["nut_af"],p["nut_thickness"],(x,yy,cz+p["nut_backwall"]))
            nut=nut.cut(cylinder(p["bolt_diameter"]/2,p["nut_thickness"]+.2,(x,yy,cz+p["nut_backwall"]-.1)))
            bolt=fused([cylinder(p["bolt_diameter"]/2,p["bolt_length"],(x,yy,0)),
                        cylinder(p["bolt_head_diameter"]/2,p["bolt_head_height"],(x,yy,-p["bolt_head_height"]))])
            no_overlap(fused([head,cap,beam]),bolt,"Beam compression screw passage")
            no_overlap(nut,bolt,"Declared beam thread envelopes")
            nb=directional_stop_witness(cap,nut,[0,0,-1],minimum_contact_area_mm2=26)
            hb=directional_stop_witness(head,bolt,[0,0,1],minimum_contact_area_mm2=30)
            driver=cylinder(p["bolt_head_diameter"]/2+1,25,(x,yy,-p["bolt_head_height"]-25))
            no_overlap(fused([head,cap,beam]),driver,"Beam underside driver reach")
            require(p["bolt_length"]>=cz+p["nut_backwall"]+p["nut_thickness"]+.5,"Beam nut engagement is incomplete")
            vertical.append({"nut_to_cap":nb,"screw_head_to_lower_head":hb,"driver_radius_mm":p["bolt_head_diameter"]/2+1})
        cx=x-p["tool_radial_clearance"];cy=p["tool_axis_y"]
        tool=shaft_witness(d/2,tip,p["marking_plane"],p["tool_top"],cx,cy)
        no_overlap(fused([head,cap,beam]),tool,"Configured compass tool")
        tool_seating=directional_stop_witness(head,tool,[-1,0,0],release_direction=[1,0,0],release_mm=.1,contact_kind="tangent")
        outer=p["pod_width"]/2-p["nut_backwall"]
        nut=hexagon(p["nut_af"],p["nut_thickness"],(x+outer-p["nut_thickness"],cy,p["side_screw_z"]),axis="x")
        nut=nut.cut(cylinder(p["bolt_diameter"]/2,p["nut_thickness"]+.2,(x+outer-p["nut_thickness"]-.1,cy,p["side_screw_z"]),(1,0,0)))
        side_nut=directional_stop_witness(head,nut,[1,0,0],release_direction=[-1,0,0],release_mm=.1,minimum_contact_area_mm2=26)
        tx=cx+d/2
        side=fused([cylinder(p["bolt_diameter"]/2,p["side_bolt_length"],(tx,cy,p["side_screw_z"]),(1,0,0)),
                    cylinder(p["bolt_head_diameter"]/2,p["bolt_head_height"],(tx+p["side_bolt_length"],cy,p["side_screw_z"]),(1,0,0))])
        no_overlap(head,side,"Side screw passage");no_overlap(nut,side,"Side screw and measured nut envelopes")
        side_contact=directional_stop_witness(tool,side,[-1,0,0],contact_kind="tangent",release_mm=.6)
        head_gap=tx+p["side_bolt_length"]-(x+p["pod_width"]/2)
        require(head_gap>=1,"Side screw head collides with pod before clamping")
        driver=cylinder(p["bolt_head_diameter"]/2+1,25,(tx+p["side_bolt_length"]+p["bolt_head_height"],cy,p["side_screw_z"]),(1,0,0))
        no_overlap(fused([head,cap,beam]),driver,"Side screw driver reach")
        released_side=side.translate((.6,0,0));release_gap=exact_distance(tool,released_side)
        require(release_gap>=.59,"Released screw still grips shaft")
        # Released shaft is re-centred before vertical extraction; retained side
        # nut stays in its top-loaded slot and cannot be mistaken for a stop.
        centred=tool.translate((p["tool_radial_clearance"],0,0))
        removal=insertion_witness(fused([head,cap,released_side,nut]),centred,distances=(0,.5,3,15,40))
        local=m[name];probes.extend([
            opening(local,[8,0,p["beam_floor"]+2],[0,1,0],p["beam_width"]+2*p["beam_side_clearance"],name+" beam channel"),
            material(local,[8,0,p["beam_floor"]/2],[0,0,1],5,name+" beam floor",p["beam_floor"]),
            opening(local,[0,cy,1.5],[1,0,0],d+2*p["tool_radial_clearance"],name+" tool bore"),
            opening(local,[outer-p["nut_pocket_depth"]/2,cy,p["side_screw_z"]],[0,1,0],p["nut_pocket_af"],name+" top-loaded side nut slot"),
            material(local,[outer+p["nut_backwall"]/2,cy+3,p["side_screw_z"]],[1,0,0],2.5,name+" outward nut backing",p["nut_backwall"])])
        checks.append({"head":name,"beam_floor_bearing":floor,"cap_beam_bearing":compression,"actual_printed_head_to_cap_gap_mm":gap,
                       "vertical_fasteners":vertical,"tool_to_opposed_bore_tangency":tool_seating,"side_nut_outward_backing":side_nut,
                       "side_screw_tip_to_tool":side_contact,"released_screw_gap_mm":release_gap,"tool_removal":removal,
                       "cap_release":insertion_witness(fused([head,beam]),cap,distances=(0,.2,.8,3,12)),
                       "beam_sliding_released":insertion_witness(head,beam,axis=(1,0,0),distances=(0,5,15)),
                       "working_point_mm":[cx,cy,p["marking_plane"]]})
        points.append([cx,cy,p["marking_plane"]])
    no_overlap(heads[0],heads[1],"Configured compass radius head separation")
    actual_radius=math.dist(points[0],points[1]);require(abs(actual_radius-p["radius"])<.025,"Clamped tool axes change compass radius")
    return {"clamp_heads":checks,"working_point_distance_mm":actual_radius,"named_mesh_probes":probes,
            "limits":"Metal beam, pivot, pencil and hardware are separately supplied measured envelopes. Clamping friction, shaft damage, paper reach, tip heights, scale reading and accuracy remain physical-test requirements. Thread forms are clearance envelopes only."}


def saddles(p,s,m,rows):
    base=s["spacing-base"];saddle=s["v-saddle"];mesh=m["v-saddle"]
    planes=[mesh_plane(mesh,[sign/math.sqrt(2),0,1/math.sqrt(2)],"V face "+str(sign),
                       lambda c:(c[:,2]>p["v_root_z"]+.1)&(c[:,2]<p["saddle_height"]-.1)) for sign in (-1,1)]
    sockets=[];placed=[];probes=[]
    for q in rows["v-saddle"]["metadata"]["assembly_poses"]:
        y=q["translate_mm"][1];obj=pose_shape(saddle,q);placed.append(obj)
        area=p["saddle_foot_width"]*p["saddle_depth"]
        sockets.append({"pose":q,"bearing":bearing_witness(base,obj,area-.02,area),
                        "withdrawal":insertion_witness(base,obj,distances=(0,.2,1,4,12,45))})
        probes.extend([opening(m["spacing-base"],[0,y,p["base_floor"]+2],[1,0,0],p["saddle_foot_width"]+2*p["socket_clearance"],"Saddle socket width"),
                       opening(m["spacing-base"],[0,y,p["base_floor"]+2],[0,1,0],p["saddle_depth"]+2*p["socket_clearance"],"Saddle socket depth"),
                       material(m["spacing-base"],[0,y,p["base_floor"]/2],[0,0,1],6,"Socket floor",p["base_floor"])])
    no_overlap(placed[0],placed[1],"Twin saddle spacing")
    cy=sum(q["translate_mm"][1] for q in rows["v-saddle"]["metadata"]["assembly_poses"])/2
    matrix=np.array([[r["normal"][0],r["normal"][2]] for r in planes]);witnesses=[]
    assembly=fused([base,*placed])
    for d in p["stock_diameters"]:
        radius=d/2;solved=np.linalg.solve(matrix,np.array([r["offset_mm"]+radius for r in planes]));cx,cz=map(float,solved)
        a=p["v_root_z"]-p["v_root_width"]/2
        require(abs(cx)<.025 and abs(cz-(a+radius*math.sqrt(2)))<.025,"Exported V planes disagree with configured axis")
        # STEP uses exact configured planes; STL-derived axis discrepancy is
        # separately bounded, avoiding tessellation noise in exact tangencies.
        z=p["base_floor"]+a+radius*math.sqrt(2)
        rod=cylinder(radius,p["stock_length"],(0,cy-p["stock_length"]/2,z),(0,1,0))
        no_overlap(assembly,rod,"Round stock in twin V saddles")
        contacts=[]
        for i,obj in enumerate(placed):
            yy=rows["v-saddle"]["metadata"]["assembly_poses"][i]["translate_mm"][1]
            for sign in (-1,1):
                limits=[-p["saddle_body_width"],-.01] if sign<0 else [.01,p["saddle_body_width"]]
                half=obj.intersect(box(limits,[yy-p["saddle_depth"],yy+p["saddle_depth"]],[p["base_floor"],p["base_floor"]+p["saddle_height"]]))
                contacts.append({"saddle":i,"face_side":sign,"line_contact":directional_stop_witness(half,rod,[0,0,-1],contact_kind="tangent")})
        witnesses.append({"stock_diameter_mm":d,"actual_mesh_axis_xz_local_mm":[cx,cz],"exact_axis_z_mm":z,
                          "root_gap_mm":z-radius-p["base_floor"]-p["v_root_z"],"separate_V_face_contacts":contacts,
                          "withdrawal":insertion_witness(assembly,rod,distances=(0,.2,1,5,25,50))})
    probes.extend([material(mesh,[0,0,10],[0,0,1],20,"Saddle central load column",p["v_root_z"]),
                   material(mesh,[p["saddle_body_width"]/2-3,0,p["saddle_height"]-1],[1,0,0],8,"Saddle outer contact lip")])
    density=1.24/1000;mass=volume(base)*density+2*volume(saddle)*density
    printed_shapes=[base,*placed];total=mass+p["assumed_stock_mass_g"]
    zrod=p["base_floor"]+p["v_root_z"]-p["v_root_width"]/2+p["stock_diameter"]/2*math.sqrt(2)
    com=(sum(np.array(t.Center().toTuple())*volume(t)*density for t in printed_shapes)+np.array([0,cy,zrod])*p["assumed_stock_mass_g"])/total
    bed=planar_surface(m["spacing-base"],0,-1);margin=bed.exterior.distance(Point(com[0],com[1]));require(bed.contains(Point(com[0],com[1])),"Assumed loaded centre of mass leaves the bed polygon")
    restoring=total/1000*9.80665*margin;overturning=p["assumed_side_force_N"]*zrod
    return {"socket_contacts":sockets,"actual_exported_V_planes":planes,"stock_contacts":witnesses,"named_mesh_probes":probes,
            "assumed_static_stability":{"printed_density_g_cm3":1.24,"assumed_stock_mass_g":p["assumed_stock_mass_g"],"loaded_com_mm":com.tolist(),
                "actual_bed_margin_mm":margin,"assumed_side_force_N":p["assumed_side_force_N"],"restoring_N_mm":restoring,"overturning_N_mm":overturning,
                "scenario_ratio":restoring/overturning,"scope":"Only this declared static scenario; no rated load, friction or dynamic restraint."},
            "limits":"Cold passive layout/inspection only. No powered-machine workholding, clamping, calibrated V angle, wear or rigidity rating. Contacts are ideal lines; actual print texture changes support."}


def depth_station(p,s,m,rows):
    base=s["station-base"];stop=pose_shape(s["collar-stop"],rows["collar-stop"]["metadata"]["assembly_poses"][0]);datum=pose_shape(s["tip-datum"],rows["tip-datum"]["metadata"]["assembly_poses"][0])
    no_overlap(base,stop,"Station carriage seating");no_overlap(base,datum,"Station removable tip datum");no_overlap(stop,datum,"Station moving stop and datum")
    bearing=planar_surface(m["collar-stop"],0,-1)
    from shapely.affinity import translate
    expected=translate(bearing,xoff=p["depth"]).intersection(planar_surface(m["station-base"],p["base_floor"],1)).area
    stop_contact=bearing_witness(base,stop,expected-.02,expected)
    datum_area=p["datum_foot_x"]*p["datum_width"]
    datum_contact=bearing_witness(base,datum,datum_area-.02,datum_area)
    shaft=cylinder(p["tool_diameter"]/2,p["tool_length"]-p["tool_tip_length"],(p["tool_tip_length"],0,p["axis_height"]),(1,0,0))
    tip=cq.Solid.makeCone(0,p["tool_diameter"]/2,p["tool_tip_length"],cq.Vector(0,0,p["axis_height"]),cq.Vector(1,0,0))
    tool=shaft.fuse(tip);assembly=fused([base,stop,datum]);no_overlap(assembly,tool,"Declared pointed tool and station")
    vcontacts=[];planes=[]
    for x in p["support_x"]:
        for sign in (-1,1):
            plane=mesh_plane(m["station-base"],[0,sign*math.sqrt(3)/2,.5],"Station V face",
                             lambda c:(abs(c[:,0]-x)<p["support_thickness"]/2+.01)&(c[:,2]>p["axis_height"]-p["tool_diameter"]+.1))
            distance=float(np.dot([0,0,p["axis_height"]],plane["normal"])-plane["offset_mm"])
            require(abs(distance-p["tool_diameter"]/2)<.025,"Actual station V plane does not touch the declared shaft")
            planes.append({**plane,"axis_to_plane_distance_mm":distance})
            yr=[-p["support_width"],-.01] if sign<0 else [.01,p["support_width"]]
            half=base.intersect(box([x-p["support_thickness"]/2,x+p["support_thickness"]/2],yr,[p["base_floor"],p["support_top"]]))
            vcontacts.append({"support_x_mm":x,"face_side":sign,"line_contact":directional_stop_witness(half,tool,[0,0,-1],contact_kind="tangent")})
    tip_contact=directional_stop_witness(datum,tool,[-1,0,0],contact_kind="tangent")
    collar=cylinder(p["collar_diameter"]/2,p["collar_thickness"],(p["depth"],0,p["axis_height"]),(1,0,0))
    collar=collar.cut(cylinder((p["tool_diameter"]+p["collar_bore_clearance"])/2,p["collar_thickness"]+.2,(p["depth"]-.1,0,p["axis_height"]),(1,0,0)))
    no_overlap(assembly,collar,"Assumed collar in fork");no_overlap(tool,collar,"Collar bore clearance")
    collar_contact=directional_stop_witness(stop,collar,[-1,0,0],minimum_contact_area_mm2=60)
    bolt_x=p["depth"]+p["sled_bolt_x"];head_z=p["base_floor"]+p["sled_height"]
    nut_roof=p["base_floor"]-p["nut_channel_floor"];nut_bottom=nut_roof-p["nut_thickness"]
    nut=hexagon(p["nut_af"],p["nut_thickness"],(bolt_x,p["clamp_axis_y"],nut_bottom))
    nut=nut.cut(cylinder(p["bolt_diameter"]/2,p["nut_thickness"]+.2,(bolt_x,p["clamp_axis_y"],nut_bottom-.1)))
    bolt=fused([cylinder(p["bolt_diameter"]/2,p["bolt_length"],(bolt_x,p["clamp_axis_y"],head_z-p["bolt_length"])),
                cylinder(p["bolt_head_diameter"]/2,p["bolt_head_height"],(bolt_x,p["clamp_axis_y"],head_z))])
    no_overlap(assembly,bolt,"Station clamp screw passage");no_overlap(nut,bolt,"Station assumed thread envelopes")
    require(head_z-p["bolt_length"]>=-1e-7,"Clamp screw protrudes below bed")
    require(head_z-p["bolt_length"]<=nut_bottom,"Clamp screw does not span the full measured nut")
    fastener={"upper_screw_head":directional_stop_witness(stop,bolt,[0,0,-1],minimum_contact_area_mm2=30),
              "nut_upper_ledge":directional_stop_witness(base,nut,[0,0,1],minimum_contact_area_mm2=10),
              "screw_tip_above_bed_mm":head_z-p["bolt_length"]}
    released=bolt.translate((0,0,.6));require(exact_distance(stop,released)>.19,"Released clamp head still bears")
    travel=[]
    for depth in [p["depth_min"],p["depth"],p["depth_max"]]:
        moved=stop.translate((depth-p["depth"],0,0));n=nut.translate((depth-p["depth"],0,0))
        no_overlap(fused([base,datum]),moved,"Carriage sampled travel");no_overlap(base,n,"Sliding nut travel")
        travel.append({"depth_mm":depth,"carriage_bearing":bearing_witness(base,moved,2000),
                       "nut_upper_bearing":directional_stop_witness(base,n,[0,0,1],minimum_contact_area_mm2=10)})
    data_plane=mesh_plane(m["tip-datum"],[1,0,0],"Actual tip/measurement datum",lambda c:c[:,2]>10)
    ear_plane=mesh_plane(m["collar-stop"],[-1,0,0],"Actual lateral setting ear",lambda c:(c[:,2]>p["sled_height"]+1)&(c[:,1]>p["fork_width"]/2+.1))
    collar_plane=mesh_plane(m["collar-stop"],[1,0,0],"Actual collar stop front",lambda c:(c[:,2]>p["sled_height"]+1)&(abs(c[:,1])<p["fork_width"]/2-.1))
    datum_x=data_plane["offset_mm"];ear_x=-ear_plane["offset_mm"]+p["depth"];front_x=collar_plane["offset_mm"]+p["depth"]
    require(abs(ear_x-front_x)<.025 and abs(front_x-datum_x-p["depth"])<.025,"Setting ears do not reproduce collar distance from tip")
    measuring_jaws=[box([0,2],[19,23],[24,30]),box([p["depth"]-2,p["depth"]],[19,23],[24,30])]
    for jaw in measuring_jaws:no_overlap(assembly,jaw,"Declared external measurement-jaw access")
    driver=cylinder(p["collar_driver_diameter"]/2,25,(p["depth"]+p["collar_thickness"]/2,0,p["axis_height"]+p["collar_diameter"]/2))
    no_overlap(assembly,driver,"Top collar screw access")
    clamp_driver=cylinder(p["bolt_head_diameter"]/2+1,25,(bolt_x,p["clamp_axis_y"],head_z+p["bolt_head_height"]))
    no_overlap(fused([base,stop,datum,tool,collar]),clamp_driver,"Station clamp screwdriver access")
    probes=[opening(m["station-base"],[50,p["clamp_axis_y"],1],[0,1,0],p["nut_channel_width"],"Underside sliding nut channel"),
            opening(m["station-base"],[50,p["clamp_axis_y"],5],[0,1,0],p["bolt_diameter"]+p["bolt_clearance"],"Clamp screw through-slot"),
            material(m["station-base"],[50,p["clamp_axis_y"]+3,4.5],[0,0,1],2.5,"Nut upward bearing ledge thickness",p["nut_channel_floor"]),
            opening(m["station-base"],[-7,0,4],[0,1,0],p["datum_width"]+2*p["datum_clearance"],"Datum socket width"),
            material(m["station-base"],[-7,0,1],[0,0,1],2.4,"Datum socket floor",p["datum_floor"]),
            opening(m["collar-stop"],[-4,0,p["axis_height"]-p["base_floor"]],[0,1,0],p["fork_opening"],"Collar fork projected opening"),
            material(m["collar-stop"],[12,10,6],[0,0,1],12,"Collar carriage plate",p["sled_height"])]
    return {"carriage_seating":stop_contact,"removable_datum_seating":datum_contact,"actual_exported_V_planes":planes,
            "separate_V_face_contacts":vcontacts,"tip_point_contact":tip_contact,"collar_front_contact":collar_contact,
            "clamp_hardware":fastener,"released_clamp_head_gap_mm":exact_distance(stop,released),"sampled_adjustment_travel":travel,
            "actual_setting_planes":{"datum":data_plane,"lateral_ear":ear_plane,"collar_stop":collar_plane,"measured_setting_distance_mm":front_x-datum_x},
            "tool_and_collar_withdrawal":insertion_witness(assembly,fused([tool,collar]),distances=(0,.2,1,5,15,45)),
            "empty_carriage_withdrawal":insertion_witness(fused([base,datum]),stop,distances=(0,.2,1,5,15,45)),
            "empty_datum_withdrawal":insertion_witness(base,datum,distances=(0,.2,1,5,15,45)),"named_mesh_probes":probes,
            "limits":"Cold manual collar setting only. Measure the distance externally using accessible lateral ears; no printed scale is a calibration. Generic tool tip and plain-shank regions must match the actual tool. Clamp torque, wear, tip damage and achieved drilling depth require physical verification."}

def coupon(p,s,m,rows):
    r=p["rule"];v=p["saddles"];b=p["beam"];t=p["station"];probes=[];rules=[];footfits=[]
    for y,c in zip((-28,0,28),p["rule_allowances"]):
        rule=box([-r["rule_length"]/2,r["rule_length"]/2],[y-r["rule_width"]/2,y+r["rule_width"]/2],
                 [r["plate_thickness"]-r["rule_thickness"],r["plate_thickness"]])
        rules.append({"side_allowance_mm":c,"floor_contact":bearing_witness(s["rule-fit-strip"],rule,40*r["rule_width"]-.02),
                      "lift":insertion_witness(s["rule-fit-strip"],rule,distances=(0,.2,1,5))})
        probes.append(opening(m["rule-fit-strip"],[0,y,r["plate_thickness"]-r["rule_thickness"]/2],[0,1,0],r["rule_width"]+c,"Coupon measured rule slot"))
    area=v["saddle_foot_width"]*v["saddle_depth"]
    for x,c in zip((-48,0,48),p["foot_clearances"]):
        foot=s["saddle-foot-gauge"].translate((x,0,v["base_floor"]))
        footfits.append({"clearance_per_side_mm":c,"bearing":bearing_witness(s["saddle-fit-strip"],foot,area-.02,area),
                         "removal":insertion_witness(s["saddle-fit-strip"],foot,distances=(0,.2,1,4,12))})
        probes.extend([opening(m["saddle-fit-strip"],[x,0,v["base_floor"]+2],[1,0,0],v["saddle_foot_width"]+2*c,"Coupon foot slot width"),
                       opening(m["saddle-fit-strip"],[x,0,v["base_floor"]+2],[0,1,0],v["saddle_depth"]+2*c,"Coupon foot slot depth")])
    pod=s["side-clamp-pod"];outer=b["pod_width"]/2-b["nut_backwall"]
    nut=hexagon(b["nut_af"],b["nut_thickness"],(outer-b["nut_thickness"],0,b["side_screw_z"]),axis="x")
    nut=nut.cut(cylinder(b["bolt_diameter"]/2,b["nut_thickness"]+.2,(outer-b["nut_thickness"]-.1,0,b["side_screw_z"]),(1,0,0)))
    nut_seat=directional_stop_witness(pod,nut,[1,0,0],release_direction=[-1,0,0],release_mm=.1,minimum_contact_area_mm2=26)
    shaft=cylinder(b["pencil_diameter"]/2,35,(-b["tool_radial_clearance"],0,-10))
    no_overlap(pod,shaft,"Coupon pencil shaft")
    shaft_contact=directional_stop_witness(pod,shaft,[-1,0,0],release_direction=[1,0,0],release_mm=.1,contact_kind="tangent")
    tx=b["pencil_diameter"]/2-b["tool_radial_clearance"]
    bolt=fused([cylinder(b["bolt_diameter"]/2,b["side_bolt_length"],(tx,0,b["side_screw_z"]),(1,0,0)),
                cylinder(b["bolt_head_diameter"]/2,b["bolt_head_height"],(tx+b["side_bolt_length"],0,b["side_screw_z"]),(1,0,0))])
    no_overlap(pod,bolt,"Coupon screw passage");no_overlap(nut,bolt,"Coupon measured nut/thread envelopes")
    screw_contact=directional_stop_witness(shaft,bolt,[-1,0,0],contact_kind="tangent",release_mm=.6)
    probes.extend([opening(m["side-clamp-pod"],[0,0,1.5],[1,0,0],b["pencil_diameter"]+2*b["tool_radial_clearance"],"Actual pencil bore coupon"),
                   opening(m["side-clamp-pod"],[outer-b["nut_pocket_depth"]/2,0,b["side_screw_z"]],[0,1,0],b["nut_pocket_af"],"Actual side nut top slot"),
                   material(m["side-clamp-pod"],[outer+b["nut_backwall"]/2,3,b["side_screw_z"]],[1,0,0],2.5,"Actual outward nut backing",b["nut_backwall"])])
    base=s["station-channel-section"];bridge=s["station-clamp-bridge"].translate((0,0,t["base_floor"]))
    contact=bearing_witness(base,bridge,2000)
    bx=t["sled_bolt_x"];by=t["clamp_axis_y"];roof=t["base_floor"]-t["nut_channel_floor"]
    snut=hexagon(t["nut_af"],t["nut_thickness"],(bx,by,roof-t["nut_thickness"]))
    snut=snut.cut(cylinder(t["bolt_diameter"]/2,t["nut_thickness"]+.2,(bx,by,roof-t["nut_thickness"]-.1)))
    upper=directional_stop_witness(base,snut,[0,0,1],minimum_contact_area_mm2=10)
    hz=t["base_floor"]+t["sled_height"]
    sb=fused([cylinder(t["bolt_diameter"]/2,t["bolt_length"],(bx,by,hz-t["bolt_length"])),
              cylinder(t["bolt_head_diameter"]/2,t["bolt_head_height"],(bx,by,hz))])
    no_overlap(fused([base,bridge]),sb,"Coupon clamp screw passage")
    head=directional_stop_witness(bridge,sb,[0,0,-1],minimum_contact_area_mm2=30)
    probes.extend([opening(m["station-channel-section"],[0,by,1],[0,1,0],t["nut_channel_width"],"Actual underside nut groove"),
                   opening(m["station-channel-section"],[0,by,5],[0,1,0],t["bolt_diameter"]+t["bolt_clearance"],"Actual screw slot"),
                   material(m["station-channel-section"],[0,by+3,4.5],[0,0,1],2.5,"Actual upper nut ledge thickness",t["nut_channel_floor"])])
    return {"rule_channel_fits":rules,"saddle_foot_fits":footfits,
            "actual_side_clamp_interface":{"nut_outward_bearing":nut_seat,"shaft_bore_tangency":shaft_contact,"screw_tip_tangency":screw_contact},
            "actual_station_clamp_interface":{"bridge_bearing":contact,"nut_upper_bearing":upper,"screw_head_bearing":head,
                "empty_bridge_removal":insertion_witness(base,bridge,distances=(0,.2,1,4,12))},
            "named_mesh_probes":probes,"limits":"These are real interface/print-orientation coupons. Physical fit, support removal damage, bolt torque and grip must be checked before using a full layout fixture."}

def validate(variant,p,directory):
    directory=Path(directory);manifest=json.loads((directory/"exports.json").read_text())
    require(manifest["variant"]==variant and manifest["parameters"]==p,"Validator inputs differ from manifest")
    rows={r["name"]:r for r in manifest["parts"]};shapes={};meshes={};identities={}
    for name,row in rows.items():
        stl,step=directory/row["stl"],directory/row["step"]
        require(sha(stl)==row["stl_sha256"] and sha(step)==row["step_sha256"],"Model bytes differ from manifest")
        shapes[name]=cq.importers.importStep(str(step)).val();meshes[name]=load_mesh(stl)
        require(shapes[name].isValid() and len(shapes[name].Solids())==1,"STEP solid invalid")
        metadata=row["metadata"];poses=metadata.get("assembly_poses",[])
        require(poses and len(poses)==metadata.get("quantity"),"Assembly quantities and poses differ")
        require(metadata.get("critical_z_mm"),"Critical print layers missing")
        for q in poses:pose_matrix(q)
        identities[name]={"stl_sha256":sha(stl),"step_sha256":sha(step)}
    functions={"centre-finding-square":centre,"beam-compass-heads":compass,"twin-v-saddles":saddles,"depth-collar-setting-station":depth_station,"interface-and-contact-coupons":coupon}
    require(variant in functions,"Unknown family variant")
    functional=functions[variant](p,shapes,meshes,rows)
    sections={name:mesh_sections(mesh,rows[name]["metadata"]["critical_z_mm"],name) for name,mesh in meshes.items()}
    return {"status":"PASS","family":"layout-assist-fixtures","variant":variant,
            "validation_source_sha256":sha(__file__),"validated_exports":identities,
            "functional_checks":functional,"actual_exported_mesh_sections":sections,
            "minimum_required_exposed_feature_mm":1.3,
            "qualification_scope":"Exact reimported STEP and independent STL measurements; actual slicer evidence is separate. No physical fit, strength, creep, printed angle, friction or calibrated metrology claim."}
