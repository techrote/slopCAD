"""Independent tests on exported STL and reimported STEP, not source solids.

Named surrogate envelopes are explicit assumptions to measure before use. Finite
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


def rests(base,base_mesh,rest,rest_mesh,poses,p,label):
    rows=[];foot_area=planar_surface(rest_mesh,0,-1).area
    floor=p["floor"]-p["seat_depth"]
    for i,pose in enumerate(poses):
        x,y,z=pose["translate_mm"]
        require(abs(z-floor)<1e-8,f"{label}: floating or sunken foot placement")
        moved=pose_shape(rest,pose)
        rows.append({"pose":pose,"contact":bearing_witness(base,moved,foot_area*.999,foot_area),
                     "removal":insertion_witness(base,moved,distances=(0,.2,1,3,12,35)),
                     "socket_x":opening(base_mesh,[x,y,floor+1],[1,0,0],p["foot_x"]+2*p["seat_clearance"],f"{label} {i} socket X"),
                     "socket_y":opening(base_mesh,[x,y,floor+1],[0,1,0],p["foot_y"]+2*p["seat_clearance"],f"{label} {i} socket Y"),
                     "socket_floor":material(base_mesh,[x,y,floor/2],[0,0,1],2.4,f"{label} {i} socket floor",floor)})
    return rows


def instrument(fixed,envelope,label,minimum_contact):
    return {"label":label,"fit":no_overlap(fixed,envelope,label),
            "contact":bearing_witness(fixed,envelope,minimum_contact),
            "withdrawal":insertion_witness(fixed,envelope,distances=(0,.2,1,5,15,40)),
            "scope":"Declared generic flat contact/envelope witness; replace with measured instrument geometry before relying on fit."}


def square(p,s,m,rows):
    sw,sl,bl,bw=p["stock_width"],p["stock_length"],p["blade_length"],p["blade_width"]
    by=sl/2-bw/2;c=p["floor"]+p["rest_rise"]
    supports=[];checks=[]
    for name in ("stock-rest","blade-rest"):
        checks.extend(rests(s["square-nest"],m["square-nest"],s[name],m[name],rows[name]["metadata"]["assembly_poses"],p,name))
        supports.extend(pose_shape(s[name],q) for q in rows[name]["metadata"]["assembly_poses"])
    witness=box([-sw/2,sw/2],[-sl/2,sl/2],[c,c+p["stock_thickness"]]).fuse(
        box([sw/2-.5,sw/2+bl],[by-bw/2,by+bw/2],[c+p["blade_face_offset"],c+p["blade_face_offset"]+p["blade_thickness"]]))
    assembled=fused([s["square-nest"],*supports])
    probes=[material(m["square-nest"],[-sw/2-p["instrument_clearance"]-p["wall"]/2,sl*.45,p["height"]-1],
                     [1,0,0],2.4,"Square stock outer guard"),
            material(m["square-nest"],[sw/2+bl*.55,by-p["blade_width"]/2-p["instrument_clearance"]-p["wall"]/2,3],
                     [0,0,1],5,"Square finger recess residual floor")]
    return {"support_seating":checks,"instrument":instrument(assembled,witness,"Square assumed stock/blade",300),"named_mesh_probes":probes}


def micrometer(p,s,m,rows):
    a=p["frame_contact_span"]/2;b=p["frame_back_y"];half=p["frame_band_width"]/2;c=p["floor"]+p["rest_rise"]
    base=s["frame-cradle"];poses=rows["frame-rest"]["metadata"]["assembly_poses"]
    seating=rests(base,m["frame-cradle"],s["frame-rest"],m["frame-rest"],poses,p,"Frame rest")
    assembly=fused([base,*[pose_shape(s["frame-rest"],q) for q in poses]])
    frame=fused([box([-a-half,a+half],[-b-half,-b+half],[c,c+p["frame_thickness"]]),
                 box([-a-half,-a+half],[-b,p["arm_contact_y"]+half],[c,c+p["frame_thickness"]]),
                 box([a-half,a+half],[-b,p["arm_contact_y"]+half],[c,c+p["frame_thickness"]])])
    sensitive={"anvil":box([-a,-a+20],[-5,5],[c-p["sensitive_drop"],c+6]),
               "spindle":box([-a+22,a+8],[-5,5],[c-p["sensitive_drop"],c+8]),
               "sleeve-thimble":box([a-2,p["thimble_end_x"]],[-p["sensitive_half_width"],p["sensitive_half_width"]],[c-p["sensitive_drop"],c+13])}
    clearances={}
    for name,body in sensitive.items():
        result=no_overlap(assembly,body,name)
        require(result["minimum_gap_mm"]>=.9,f"Micrometer {name} is not unloaded")
        result["withdrawal"]=insertion_witness(assembly,body,distances=(0,1,10,35))
        clearances[name]=result
    probes=[material(m["frame-cradle"],[a+20,p["arm_contact_y"],2],[0,0,1],5,"Thimble branch floor",p["floor"]),
            material(m["frame-cradle"],[-a-half-p["instrument_clearance"]-p["wall"]/2,0,20],[1,0,0],4,"Micrometer exterior guard")]
    return {"support_seating":seating,"frame":instrument(assembly,frame,"Generic frame bands",350),
            "sensitive_measuring_parts":clearances,"named_mesh_probes":probes}


def pcb(p,s,m,rows):
    base=s["rail-base"];ry=p["board_width"]/2+p["rail_board_margin"]
    half=p["rail_width"]/2+p["slide_clearance"];outer=ry+half+p["guide_wall"]
    g=p["guide_depth"];t=p["carriage_plate"];h=g+t;bottom=p["rail_height"]-g
    top=p["rail_height"]+t;py=p["board_width"]/2-p["post_width"]/2-p["board_side_margin"]
    centres=[-p["board_length"]/2-p["board_end_clearance"],p["board_length"]/2+p["board_end_clearance"]]
    travel=p["rail_length"]/2-p["end_bar_width"]-p["carriage_length"]/2-p["end_stop_clearance"]
    original_pose={"rotate_xyz_deg":[180,0,0],"translate_mm":[0,0,h]}
    car=pose_shape(s["sliding-carriage"],original_pose)
    carmesh=posed_mesh(m["sliding-carriage"],original_pose)
    assemblies=[];car_contacts=[];post_contacts=[]
    for i,(x,rz) in enumerate(zip(centres,[0,180])):
        expected={"rotate_xyz_deg":[180,0,rz],"translate_mm":[x,0,bottom+h]}
        got=rows["sliding-carriage"]["metadata"]["assembly_poses"][i]
        require(np.allclose(pose_matrix(got),pose_matrix(expected)),"Carriage export/assembly transform mismatch")
        placed=pose_shape(s["sliding-carriage"],got);assemblies.append(placed)
        expected_area=2*p["carriage_length"]*p["rail_width"]
        car_contacts.append(bearing_witness(base,placed,expected_area-.01,expected_area))
        for j,y in enumerate((-py,py)):
            q=rows["board-edge-rest"]["metadata"]["assembly_poses"][2*i+j]
            expect={"rotate_xyz_deg":[0,0,rz],"translate_mm":[x,y,top]}
            require(np.allclose(pose_matrix(q),pose_matrix(expect)),"Edge-rest pose differs from throughbolt locations")
            post=pose_shape(s["board-edge-rest"],q);assemblies.append(post)
            area=planar_surface(m["board-edge-rest"],0,-1).area
            post_contacts.append(bearing_witness(placed,post,area-.01,area))
    for i,a in enumerate(assemblies):
        for b in assemblies[i+1:]:no_overlap(a,b,"Printed PCB assembly")
    assembly=fused([base,*assemblies])
    z=top+p["post_rise"]
    board=box([-p["board_length"]/2,p["board_length"]/2],[-p["board_width"]/2,p["board_width"]/2],[z,z+p["board_thickness"]])
    keep=p["component_edge_keepout"]
    component=box([-p["board_length"]/2+keep,p["board_length"]/2-keep],
                  [-p["board_width"]/2+keep,p["board_width"]/2-keep],[z-p["component_drop"],z])
    component_check=no_overlap(assembly,component,"PCB underside component envelope")
    require(component_check["minimum_gap_mm"]>=2-1e-6,"PCB component envelope is too close to printed support")
    sides=[];side_hardware=[];released_hardware=[]
    for sign in (-1,1):
        inner=sign*(ry+half);rail_outer=sign*(ry+p["rail_width"]/2)
        nstart=inner+sign*(p["nut_depth"]-p["nut_thickness"])
        nut=hexagon(p["nut_af"],p["nut_thickness"],(0,nstart,g/2),sign,"y")
        nut=nut.cut(cylinder(p["bolt_diameter"]/2,p["nut_thickness"]+.2,
                             (0,nstart-sign*.1,g/2),(0,sign,0)))
        rot={"rotate_xyz_deg":[-90*sign,0,0],"translate_mm":[0,0,0]}
        face_area=math.sqrt(3)/2*p["nut_af"]**2-math.pi*(p["bolt_clearance_d"]/2)**2
        contact=bearing_witness(pose_shape(car,rot),pose_shape(nut,rot),face_area-.01,face_area)
        bolt=cylinder(p["bolt_diameter"]/2,p["thumb_bolt_length"],(0,rail_outer,g/2),(0,sign,0))
        bolt=bolt.fuse(cylinder(p["thumb_head_diameter"]/2,p["thumb_head_height"],
                               (0,rail_outer+sign*p["thumb_bolt_length"],g/2),(0,sign,0)))
        no_overlap(car,nut,"Side nut recess");no_overlap(car,bolt,"Side screw passage")
        no_overlap(nut,bolt,"Declared threaded envelopes")
        require(sign*(rail_outer+sign*p["thumb_bolt_length"])-outer>=1,"Side screw head lacks clearance")
        world=bolt.translate((centres[0],0,bottom))
        no_overlap(base,world,"Side screw active rail contact")
        require(exact_distance(base,world)<1e-6,"Side screw cannot reach rail")
        advanced=world.translate((0,-sign*.05,0));v=overlap(base,advanced)
        require(v>1e-6,"Side screw has no rail stop")
        released=bolt.translate((0,sign*.6,0))
        release_gap=exact_distance(base,released.translate((centres[0],0,bottom)))
        require(release_gap>=.59,"Released side screw still reaches rail")
        side_hardware.extend([nut,bolt]);released_hardware.extend([nut,released])
        sides.append({"sign":sign,"nut_backing_contact":contact,"active_tip_gap_mm":exact_distance(base,world),
                      "inward_0_05_mm_intersection_mm3":v,"release_mm":.6,"released_gap_mm":release_gap,
                      "thread_scope":"Solid cylindrical clearance envelope only; no thread form, torque or fastening strength qualification"})
    posts=[];post_hardware=[];driver_checks=[]
    ntop=p["post_rise"]+p["post_stop_height"];nseat=ntop-p["nut_depth"]
    for y in (-py,py):
        x=-p["post_bolt_back"]
        post=s["board-edge-rest"].translate((0,y,h))
        nut=hexagon(p["nut_af"],p["nut_thickness"],(x,y,h+nseat))
        nut=nut.cut(cylinder(p["bolt_diameter"]/2,p["nut_thickness"]+.2,(x,y,h+nseat-.1)))
        nut_area=math.sqrt(3)/2*p["nut_af"]**2-math.pi*(p["bolt_clearance_d"]/2)**2
        nut_contact=bearing_witness(post,nut,nut_area-.01,nut_area)
        bolt=cylinder(p["bolt_diameter"]/2,p["post_bolt_length"],(x,y,g))
        head=cylinder(p["post_bolt_head_diameter"]/2,p["post_bolt_head_height"],(x,y,g-p["post_bolt_head_height"]))
        bolt=bolt.fuse(head)
        no_overlap(car,bolt,"Post bolt in carriage");no_overlap(post,bolt,"Post bolt in edge rest")
        no_overlap(nut,bolt,"Post fastener thread envelopes")
        require(g+p["post_bolt_length"]>=h+nseat+p["nut_thickness"]+.5,"Post screw does not traverse the nut")
        inversion={"rotate_xyz_deg":[180,0,0],"translate_mm":[0,0,0]}
        ha=math.pi*((p["post_bolt_head_diameter"]/2)**2-(p["bolt_clearance_d"]/2)**2)
        head_contact=bearing_witness(pose_shape(car,inversion),pose_shape(head,inversion),ha-.01,ha)
        driver=cylinder(p["post_bolt_head_diameter"]/2+.5,25,(x,y,g-p["post_bolt_head_height"]-25))
        driver_checks.append(no_overlap(car,driver,"Post bolt driver from below before rail assembly"))
        posts.append(post);post_hardware.extend([nut,bolt])
        driver_checks[-1].update({"nut_seating":nut_contact,"head_bearing":head_contact})
    travel_group=fused([car,*posts,*post_hardware,*released_hardware])
    travel_checks=[]
    for x in (-travel,-travel/2,0,travel/2,travel):
        moved=travel_group.translate((x,0,bottom))
        travel_checks.append({"x_mm":x,**no_overlap(base,moved,"Released single-carriage travel")})
    removal=insertion_witness(base,travel_group.translate((centres[0],0,bottom)),distances=(0,.2,1,5,15,35))
    all_hardware=[]
    for x,rz in zip(centres,[0,180]):
        q={"rotate_xyz_deg":[0,0,rz],"translate_mm":[x,0,bottom]}
        all_hardware.extend(pose_shape(v,q) for v in [*side_hardware,*post_hardware])
    for item in all_hardware:
        no_overlap(assembly,item,"Installed hardware/printed assembly")
        no_overlap(board,item,"Board/hardware");no_overlap(component,item,"Component/hardware")
    probes=[material(m["rail-base"],[20,ry,5],[0,0,1],12,"Rail height",p["rail_height"]),
            material(m["rail-base"],[20,ry,7],[0,1,0],10,"Rail width",p["rail_width"]),
            material(m["rail-base"],[p["rail_length"]/2-p["end_bar_width"]/2,0,2],[0,0,1],4.8,"End crossbar",p["base_bar_height"]),
            opening(carmesh,[8,ry,g/2],[0,1,0],p["rail_width"]+2*p["slide_clearance"],"Guide channel away from screw"),
            opening(carmesh,[0,ry+half+.5,g/2],[0,0,1],p["nut_af"]+2*p["nut_fit"],"Side hex nut AF"),
            material(carmesh,[2.8,ry+half+p["nut_depth"]+.6,g/2],[0,1,0],2,"Side nut back wall",p["guide_wall"]-p["nut_depth"]),
            opening(m["board-edge-rest"],[-p["post_bolt_back"],0,3],[0,1,0],p["bolt_clearance_d"],"Post bolt bore"),
            opening(m["board-edge-rest"],[-p["post_bolt_back"],0,ntop-1],[0,1,0],p["nut_af"]+2*p["nut_fit"],"Post nut AF"),
            material(m["board-edge-rest"],[-p["post_back"]+.5,0,ntop-1],[1,0,0],2,"Post nut end wall")]
    return {"carriage_gravity_contact":car_contacts,"edge_rest_gravity_contact":post_contacts,
            "board":instrument(assembly,board,"Measured rectangular PCB envelope",150),
            "component_clearance":component_check,"side_clamp_witnesses":sides,
            "post_fastener_witnesses":driver_checks,"single_carriage_travel":travel_checks,
            "travel_scope":"Opposite carriage removed; clamp screws retracted 0.6 mm. Two fitted carriages require separation at least their length.",
            "carriage_removal":removal,"named_mesh_probes":probes,
            "limits":"Cold and unpowered use; no thermal, ESD, torque, grip/friction or board stress qualification"}


def swap_xy(shape):
    return shape.rotate((0,0,0),(0,0,1),90).mirror("YZ")


def corner(p,s,m,rows):
    body=s["corner-fixture"];mesh=m["corner-fixture"];f=p["floor"];w=p["fence_thickness"]
    length=p["arm_length"];wp=p["workpiece_width"]
    probes=[material(mesh,[length*.6,12,2],[0,0,1],6,"Inner clamp landing",f),
            material(mesh,[length*.6,p["glue_channel_width"]/2,2],[0,0,1],4.8,"Glue groove floor",f-p["glue_channel_depth"]),
            material(mesh,[length*.53,-w/2,16],[0,1,0],6,"Fence post between windows"),
            opening(mesh,[0,0,3],[1,0,0],2*p["corner_relief_radius"],"Corner relief X diameter")]
    accesses=[];operating=[]
    workpieces=[box([0,length],[0,wp],[f,f+p["fence_height"]]),
                box([0,wp],[wp,length],[f,f+p["fence_height"]])]
    piece_checks=[instrument(body,part,f"Generic glue-up stock {i}",1000) for i,part in enumerate(workpieces)]
    no_overlap(workpieces[0],workpieces[1],"Two reference workpieces")
    for station in p["clamp_stations"]:
        z=f+p["window_bottom"]+1
        access=box([station-p["jaw_width"]/2,station+p["jaw_width"]/2],
                   [-w-p["jaw_depth"],p["jaw_depth"]],[z,z+p["jaw_height"]])
        for name,cut in (("Y-fence",access),("X-fence",swap_xy(access))):
            accesses.append({"station_mm":station,"fence":name,**no_overlap(body,cut,"Empty-window jaw insertion")})
        probes.append(opening(mesh,[station,-w/2,z],[1,0,0],p["window_width"],"Rectangular clamp port"))
        roof_z=f+p["window_bottom"]+p["window_straight_height"]+p["window_width"]/4
        probes.append(opening(mesh,[station,-w/2,roof_z],[1,0,0],p["window_width"]/2,"45-degree port roof midsection"))
        # A separate generic external C-clamp witness. Its upper spine clears
        # both fences; the two contact pads straddle a wall and 18 mm stock.
        z0=f+p["fence_height"]-12;z1=z0+8
        left=station-6;right=station+6;spine=f+p["fence_height"]+4
        rear_pad=box([left,right],[-w-2,-w],[z0,z1])
        front_pad=box([left,right],[wp,wp+2],[z0,z1])
        clamp=fused([rear_pad,front_pad,box([left,right],[-w-4,-w-2],[z0,spine+4]),
                     box([left,right],[wp+2,wp+4],[z0,spine+4]),
                     box([left,right],[-w-4,wp+4],[spine,spine+4])])
        for i,sh in enumerate((clamp,swap_xy(clamp))):
            no_overlap(body,sh,"External clamp body")
            for piece in workpieces:no_overlap(piece,sh,"External clamp/workpiece")
            rear=rear_pad if i==0 else swap_xy(rear_pad)
            front=front_pad if i==0 else swap_xy(front_pad)
            # Map the wall-normal contact into the helper's downward direction.
            if i==0:
                backrot={"rotate_xyz_deg":[-90,0,0],"translate_mm":[0,0,0]}
                frontrot={"rotate_xyz_deg":[90,0,0],"translate_mm":[0,0,0]}
            else:
                backrot={"rotate_xyz_deg":[0,90,0],"translate_mm":[0,0,0]}
                frontrot={"rotate_xyz_deg":[0,-90,0],"translate_mm":[0,0,0]}
            backcheck=bearing_witness(pose_shape(body,backrot),pose_shape(rear,backrot),40)
            frontcheck=bearing_witness(pose_shape(workpieces[i],frontrot),pose_shape(front,frontrot),90)
            operating.append({"station_mm":station,"fence":i,"back_pad_contact":backcheck,
                              "workpiece_pad_contact":frontcheck,"upper_spine_clearance_mm":4})
    normals={"X":[],"Y":[]}
    for face in body.Faces():
        if face.geomType()!="PLANE" or face.Center().z<=f+2:continue
        n=face.normalAt();c=face.Center()
        if abs(c.x)<1e-6 and n.x>.999:normals["X"].append([n.x,n.y,n.z])
        if abs(c.y)<1e-6 and n.y>.999:normals["Y"].append([n.x,n.y,n.z])
    require(normals["X"] and normals["Y"],"Reference planes were not found in exported STEP")
    angle=math.degrees(math.acos(np.clip(np.dot(normals["X"][0],normals["Y"][0]),-1,1)))
    require(abs(angle-90)<1e-7,"Exported reference angle is not 90 degrees")
    return {"workpiece_gravity_bearing":piece_checks,"empty_fixture_jaw_access":accesses,
            "external_clamp_envelopes":operating,"reference_angle_deg":angle,
            "named_mesh_probes":probes,
            "limits":"CAD reference angle only. Printed squareness, clamp force, creep, glue compatibility and loads are unqualified. Window access and operating C-clamp are separate declared envelopes."}


def coupon(p,s,m,rows):
    count=len(p["coupon_clearances"]);length=26*count+10;checks=[]
    floor=p["floor"]-p["seat_depth"]
    expected_area=planar_surface(m["rest-gauge"],0,-1).area
    for i,c in enumerate(p["coupon_clearances"]):
        x=-length/2+18+26*i
        pose={"rotate_xyz_deg":[0,0,0],"translate_mm":[x,0,floor]}
        placed=pose_shape(s["rest-gauge"],pose)
        checks.append({"clearance_per_side_mm":c,"x_mm":x,
                       "contact":bearing_witness(s["seat-gauge"],placed,expected_area-.01,expected_area),
                       "removal":insertion_witness(s["seat-gauge"],placed,distances=(0,.2,1,5,20)),
                       "socket_x":opening(m["seat-gauge"],[x,0,floor+1],[1,0,0],p["foot_x"]+2*c,"Coupon socket X"),
                       "socket_y":opening(m["seat-gauge"],[x,0,floor+1],[0,1,0],p["foot_y"]+2*c,"Coupon socket Y"),
                       "floor":material(m["seat-gauge"],[x,0,1],[0,0,1],2.4,"Coupon socket floor",floor)})
    hardware=[]
    for x,d,af in zip([-24,0,24],p["gauge_bolt_holes"],p["gauge_nut_pockets"]):
        hardware.append({"bolt_hole":opening(m["hardware-gauge"],[x,0,2],[0,1,0],d,"Hardware gauge bolt bore"),
                         "nut_af":opening(m["hardware-gauge"],[x,0,7],[0,1,0],af,"Hardware gauge nut AF")})
    q=p["window_coupon"];f=q["floor"];w=q["fence_thickness"]
    ports=[opening(m["window-section"],[0,-w/2,f+q["window_bottom"]+1],[1,0,0],q["window_width"],"Coupon straight port"),
           opening(m["window-section"],[0,-w/2,f+q["window_bottom"]+q["window_straight_height"]+q["window_width"]/4],
                   [1,0,0],q["window_width"]/2,"Coupon diagonal roof section"),
           material(m["window-section"],[0,12,2],[0,0,1],6,"Window coupon floor",f)]
    c=p["side_clamp"];g=c["guide_depth"];h=g+c["carriage_plate"];bottom=c["rail_height"]-g
    slot=c["rail_width"]/2+c["slide_clearance"];outer=slot+c["guide_wall"]
    section_pose=rows["side-clamp-section"]["metadata"]["assembly_poses"][0]
    rail_pose=rows["mating-rail"]["metadata"]["assembly_poses"][0]
    expected_section={"rotate_xyz_deg":[180,0,0],"translate_mm":[90,60,bottom+h]}
    expected_rail={"rotate_xyz_deg":[0,0,0],"translate_mm":[90,60,0]}
    require(np.allclose(pose_matrix(section_pose),pose_matrix(expected_section)),"Coupon section is not seated in its documented pose")
    require(np.allclose(pose_matrix(rail_pose),pose_matrix(expected_rail)),"Coupon rail pose differs from the contact fixture")
    rail=pose_shape(s["mating-rail"],rail_pose);section=pose_shape(s["side-clamp-section"],section_pose)
    area=p["side_section_length"]*c["rail_width"]
    contact=bearing_witness(rail,section,area-.01,area)
    travel=[]
    for dx in (-p["side_travel_half"],0,p["side_travel_half"]):
        moved=section.translate((dx,0,0))
        travel.append({"offset_x_mm":dx,"bearing":bearing_witness(rail,moved,area-.01,area)})
    inverse={"rotate_xyz_deg":[180,0,0],"translate_mm":[0,0,h]}
    original=pose_shape(s["side-clamp-section"],inverse);om=posed_mesh(m["side-clamp-section"],inverse)
    nstart=slot+c["nut_depth"]-c["nut_thickness"]
    nut=hexagon(c["nut_af"],c["nut_thickness"],(0,nstart,g/2),1,"y")
    nut=nut.cut(cylinder(c["bolt_diameter"]/2,c["nut_thickness"]+.2,(0,nstart-.1,g/2),(0,1,0)))
    rotated={"rotate_xyz_deg":[-90,0,0],"translate_mm":[0,0,0]}
    nut_area=math.sqrt(3)/2*c["nut_af"]**2-math.pi*(c["bolt_clearance_d"]/2)**2
    nut_contact=bearing_witness(pose_shape(original,rotated),pose_shape(nut,rotated),nut_area-.01,nut_area)
    bolt=cylinder(c["bolt_diameter"]/2,c["thumb_bolt_length"],(0,c["rail_width"]/2,g/2),(0,1,0))
    bolt=bolt.fuse(cylinder(c["thumb_head_diameter"]/2,c["thumb_head_height"],
                            (0,c["rail_width"]/2+c["thumb_bolt_length"],g/2),(0,1,0)))
    no_overlap(original,bolt,"Coupon horizontal bolt passage");no_overlap(nut,bolt,"Coupon nut/bolt envelopes")
    installed=bolt.translate((90,60,bottom));no_overlap(rail,installed,"Coupon screw active rail contact")
    require(exact_distance(rail,installed)<1e-6,"Coupon screw does not reach its rail")
    advanced=overlap(rail,installed.translate((0,-.05,0)))
    require(advanced>1e-6,"Coupon screw lacks a real inward rail stop")
    release=exact_distance(rail,installed.translate((0,.6,0)))
    require(release>=.59,"Coupon released screw still reaches rail")
    interface_probes=[opening(om,[8,0,g/2],[0,1,0],2*slot,"Coupon actual rail channel"),
                      opening(om,[0,slot+.5,g/2],[0,0,1],c["nut_af"]+2*c["nut_fit"],"Coupon horizontal nut AF"),
                      opening(om,[0,outer-1,g/2],[1,0,0],c["bolt_clearance_d"],"Coupon horizontal bolt diameter"),
                      material(om,[2.8,slot+c["nut_depth"]+.6,g/2],[0,1,0],2,"Coupon nut backing wall",c["guide_wall"]-c["nut_depth"]),
                      material(om,[0,0,g+c["carriage_plate"]/2],[0,0,1],5,"Coupon crown plate",c["carriage_plate"]),
                      material(m["mating-rail"],[0,0,3],[0,1,0],10,"Coupon mating rail width",c["rail_width"]),
                      material(m["mating-rail"],[0,0,3],[0,0,1],12,"Coupon mating rail height",c["rail_height"])]
    interface={"seating":contact,"travel":travel,"withdrawal":insertion_witness(rail,section,distances=(0,.2,1,6,18)),
               "nut_backing":nut_contact,"screw_inward_probe_intersection_mm3":advanced,"screw_released_gap_mm":release,
               "named_mesh_probes":interface_probes,
               "support_removal_scope":"Geometric access and actual slicer support are reviewed separately. Removal force and resulting fit need this coupon to be printed."}
    return {"seat_fits":checks,"hardware_fits":hardware,"window_section":ports,"actual_carriage_interface":interface,
            "limits":"Choose fit only after printing in the intended material and orientation. Coupon dimensions are actual CAD/STL dimensions, not predicted printed fit."}


def run(variant,p,directory):
    directory=Path(directory);manifest=json.loads((directory/"exports.json").read_text())
    require(manifest["variant"]==variant and manifest["parameters"]==p,"Validator inputs differ from export manifest")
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
    first=manifest["parts"][0]["metadata"]["assembly_poses"]
    require(len(first)==1 and np.allclose(pose_matrix(first[0]),np.eye(4)),"Assembly base must have identity pose")
    functions={"square-fork-nest":square,"micrometer-frame-cradle":micrometer,
               "pcb-slide-cradle":pcb,"corner-clamp-fixture":corner,"fit-and-window-coupons":coupon}
    require(variant in functions,"Unknown family variant")
    functional=functions[variant](p,shapes,meshes,rows)
    sections={name:mesh_sections(mesh,rows[name]["metadata"]["critical_z_mm"],name) for name,mesh in meshes.items()}
    return {"status":"PASS","family":"measurement-assembly-fixtures","variant":variant,
            "validation_source_sha256":sha(__file__),"validated_exports":identities,
            "functional_checks":functional,"actual_exported_mesh_sections":sections,
            "minimum_required_exposed_feature_mm":1.3,
            "qualification_scope":"Exact reimported STEP + independent STL measurements; actual slicer evidence is separate. No physical fit, strength, creep, printed angle or instrument manufacturer fit certification."}
