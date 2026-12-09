"""Independent exported-STL measurements and imported-STEP mechanism witnesses.

No source builder is imported. Finite sections and geometric loading witnesses
are intentionally distinguished from global thickness and physical strength.
"""
from __future__ import annotations
import itertools,json,math,sys
from pathlib import Path
import cadquery as cq
import numpy as np
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from fablib import require,load_mesh,planar_surface,section_polygons,sha256
from fab2lib import pose_shape,pose_matrix,exact_distance,bearing_witness,insertion_witness,horizontal_contact_area
from fab3lib import directional_stop_witness

def polys(g):
    if g.is_empty:return []
    return [g] if g.geom_type=="Polygon" else [p for p in g.geoms if p.geom_type=="Polygon"]
def lines(g):
    if g.is_empty:return []
    return [g] if g.geom_type=="LineString" else [p for p in g.geoms if p.geom_type=="LineString"]
def section(mesh,z):return unary_union(section_polygons(mesh,float(z)))
def box(w,d,h,x=0,y=0,z=0):
    return cq.Workplane("XY").box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()
def cyl(d,h,x=0,y=0,z=0):return cq.Solid.makeCylinder(d/2,h,cq.Vector(x,y,z))
def union(shapes):
    out=shapes[0]
    for shape in shapes[1:]:out=out.fuse(shape)
    return out
def imported(directory,row):
    shape=cq.importers.importStep(str(directory/row["step"])).val()
    require(len(shape.Solids())==1,"Witness requires one imported STEP solid")
    return shape
def placed(shape,row,index=0):return pose_shape(shape,row["metadata"]["assembly_poses"][index])
def placed_mesh(mesh,row,index=0):
    out=mesh.copy();out.apply_transform(pose_matrix(row["metadata"]["assembly_poses"][index]));return out
def no_overlap(a,b,label):
    volume=float(a.intersect(b).Volume())
    require(volume<1e-5,f"{label}: actual exported solid interference {volume:.6f} mm3")
    return volume

def boundary_metrics(g,label,minimum=1.3):
    parts=polys(g);require(bool(parts),label+": material absent")
    holes=[];rims=[];cores=[];gaps=[]
    for poly in parts:
        require(poly.is_valid and poly.area>1e-8,label+": invalid polygon")
        hh=[Polygon(r) for r in poly.interiors];holes+=hh
        rims += [poly.exterior.distance(h) for h in hh]
        # Holes from separate coplanar islands may be nested in projection:
        # e.g. a thrust annulus and its central spindle at a different height.
        # A ligament is material in one connected face, not empty space between
        # nested projections belonging to separate components.
        gaps.extend(a.distance(b) for a,b in itertools.combinations(hh,2))
        cores.append(len(polys(poly.buffer(-minimum/2))))
    require(all(n==1 for n in cores),label+": 1.3 mm offset core disappears or splits")
    require(not rims or min(rims)>=minimum-.015,label+": opening-to-exterior below minimum")
    require(not gaps or min(gaps)>=minimum-.015,label+": opening-to-opening below minimum")
    return {"components":len(parts),"holes":len(holes),"solid_area_mm2":float(g.area),
        "minimum_hole_to_exterior_mm":float(min(rims)) if rims else None,
        "minimum_hole_to_hole_mm":float(min(gaps)) if gaps else None,"offset_core_components":cores}

def exposed_and_sections(mesh,row):
    mask=(np.abs(mesh.face_normals[:,2])>1-1e-6)&(np.ptp(mesh.triangles[:,:,2],axis=1)<2e-5)
    levels=sorted(set((round(float(z),5),int(np.sign(n))) for z,n in
                     zip(mesh.triangles_center[mask,2],mesh.face_normals[mask,2])))
    faces=[{"z_mm":z,"normal_z":sign,**boundary_metrics(planar_surface(mesh,z,sign),f"{row['name']} face {z}/{sign}")}
           for z,sign in levels]
    top=float(mesh.bounds[1,2]);critical={z for z,_ in levels}|set(row["metadata"]["critical_z_mm"])
    heights=set(np.arange(.3,top,.9).round(5).tolist())
    for z in critical:
        for dz in (-.05,-.001,.001,.05):
            if 0<z+dz<top:heights.add(round(z+dz,6))
    sections=[{"z_mm":z,**boundary_metrics(section(mesh,z),f"{row['name']} section {z}")}
              for z in sorted(heights)]
    return {"status":"PASS","minimum_exposed_feature_mm":1.3,"all_horizontal_faces":faces,
        "sections":sections,"scope":"Every actual horizontal triangle-face union, both normal signs; 0.9 mm horizontal sections and ±0.001/0.05 mm around actual/declared transitions. Complete cutter/exterior boundary distances and offset cores. Finite scoped measurements, not a global thickness theorem."}

def void_width(mesh,z,x,y,half=30,axis="x"):
    line=LineString([(x-half,y),(x+half,y)]) if axis=="x" else LineString([(x,y-half),(x,y+half)])
    empty=line.difference(section(mesh,z));matches=[q for q in lines(empty) if q.distance(Point(x,y))<1e-5]
    require(len(matches)==1,"No unique measured opening")
    q=matches[0];require(q.length<2*half-.01,"Opening lacks its two retaining sides")
    return float(q.length)
def solid_intervals(mesh,z,start,end,min_width,count=None):
    material=lines(section(mesh,z).intersection(LineString([start,end])))
    require(bool(material),"No actual material on declared witness line")
    widths=[float(q.length) for q in material]
    if count is not None:require(len(widths)==count,"Unexpected material interval count")
    require(min(widths)>=min_width-.02,"Actual structural material interval below declared minimum")
    return {"z_mm":float(z),"start_xy_mm":start,"end_xy_mm":end,"material_widths_mm":widths,"required_mm":min_width}
def ray_floor(mesh,x,y,origin,expected):
    require(not mesh.contains([[x,y,origin]])[0],"Floor probe starts in material")
    hits,_,_=mesh.ray.intersects_location([[x,y,origin]],[[0,0,-1]],multiple_hits=True)
    require(len(hits)>=2,"No actual floor below witness")
    value=float(max(hits[:,2]));require(abs(value-expected)<.02,"Actual floor datum differs from configured support")
    return {"xy_mm":[x,y],"actual_floor_z_mm":value,"actual_remaining_floor_mm":value-float(min(hits[:,2]))}
def stability(mesh,posed_components,tools):
    hull=planar_surface(mesh,0,-1).convex_hull;rows=[]
    for label,point in [*posed_components,*tools]:
        q=Point(point[:2]);require(hull.covers(q),f"{label}: gravity projection outside actual base support hull")
        rows.append({"item":label,"centre_of_mass_mm":list(point),"inside_hull_margin_mm":float(hull.boundary.distance(q))})
    return {"status":"PASS","items":rows,"scope":"Every declared component/tool centre is inside the actual bed-contact convex hull, so any positive weighting is statically inside it. Empty homogeneous printed solids and uniform assumed tool envelopes; no lateral-force, tipping impulse, grip, friction or carrying claim."}

def spanners(p,rows,meshes,solids):
    name="spanner-gallery";mesh=meshes[name];solid=solids[name];result=[];tools=[]
    frame=boundary_metrics(planar_surface(mesh,p["floor_mm"],1),"Spanner actual floor frame")
    require(frame["minimum_hole_to_hole_mm"]>=p["frame_rail_mm"]-.02,"Actual spanner floor frame below target")
    require(frame["minimum_hole_to_exterior_mm"]>=p["frame_rail_mm"]-.02,"Actual spanner floor perimeter below target")
    for f in rows[name]["features"]:
        x=f["centre_x_mm"];seat=f["seat_z_mm"];length=f["length_mm"];head=f["head_length_mm"]
        proxy=box(f["waist_width_mm"],length-2*head,f["thickness_mm"],x,0,seat)
        for y in (-(length-head)/2,(length-head)/2):
            proxy=proxy.fuse(box(f["head_width_mm"],head,f["thickness_mm"],x,y,seat))
        bear=bearing_witness(solid,proxy,f["waist_width_mm"]*p["land_depth_mm"]*2-.01,
                            expected_contact_area_mm2=f["waist_width_mm"]*p["land_depth_mm"]*2)
        support=[]
        for y in f["support_y_mm"]:
            width=void_width(mesh,seat+.5,x,y,half=p["lane_pitch_mm"]/2-.1)
            require(abs(width-f["slot_width_mm"])<.02,"Actual spanner waist channel changed")
            support.append({"y_mm":y,"actual_channel_width_mm":width,
                "cheeks":solid_intervals(mesh,seat+.5,[x-width/2-p["cheek_mm"]-.1,y],[x+width/2+p["cheek_mm"]+.1,y],p["cheek_mm"],2)})
        win=void_width(mesh,p["floor_mm"]/2,x,0,half=p["lane_pitch_mm"]/2-.1)
        require(win>=18 and abs(win-f["finger_window_mm"][0])<.02,"Spanner finger access pinched")
        floor=ray_floor(mesh,x,length/2-head/2,seat-.1,p["floor_mm"])
        result.append({"index":f["index"],"actual_supports":support,"actual_finger_window_width_mm":win,
            "actual_head_floor":floor,"head_floor_clearance_mm":seat-floor["actual_floor_z_mm"],
            "bearing":bear,"withdrawal":insertion_witness(solid,proxy,distances=(0,1,5,25)),
            "scope":"Two measured flat noncritical waist patches; conservative rectangular head and waist envelope, no manufacturer jaw profile."})
        tools.append(proxy)
    neighbours=[]
    for a,b in itertools.combinations(range(len(tools)),2):
        gap=exact_distance(tools[a],tools[b]);require(gap>=p["minimum_finger_gap_mm"]-.01,"Spanner loaded envelopes collide")
        neighbours.append({"indices":[a,b],"actual_envelope_gap_mm":gap})
    return {"actual_floor_frame":frame,"tools":result,"loaded_neighbours":neighbours,"stability":stability(mesh,[(name,solid.Center().toTuple())],[(f"spanner-{i}",s.Center().toTuple()) for i,s in enumerate(tools)])}

def suspension(p,rows,meshes,solids,coupon=False):
    bn="coupon-root-receiver" if coupon else "suspension-base"
    un="coupon-upright-root" if coupon else "suspension-upright"
    base=placed(solids[bn],rows[bn]);base_mesh=placed_mesh(meshes[bn],rows[bn]);uprights=[];witnesses=[]
    for index,pose in enumerate(rows[un]["metadata"]["assembly_poses"]):
        upright=placed(solids[un],rows[un],index);uprights.append(upright)
        mesh=placed_mesh(meshes[un],rows[un],index)
        contact=planar_surface(base_mesh,p["floor_mm"],1).intersection(planar_surface(mesh,p["floor_mm"],-1))
        require(contact.area>=p["root_width_mm"]*p["upright_thickness_mm"]-.02,"Root lacks actual exported-mesh bearing")
        witnesses.append({"index":index,"actual_mesh_root_bearing_mm2":contact.area,
            "bearing":bearing_witness(base,upright,p["root_width_mm"]*p["upright_thickness_mm"]),
            "withdrawal":insertion_witness(base,upright,distances=(0,.2,5,p["root_depth_mm"]+3))})
    socket_z=p["floor_mm"]+p["root_depth_mm"]/2
    sx=0 if coupon else p["upright_x_mm"]
    width=void_width(meshes[bn],socket_z,sx,0,half=p["root_width_mm"])
    depth=void_width(meshes[bn],socket_z,sx,0,half=p["upright_thickness_mm"]*2,axis="y")
    require(abs(width-p["root_width_mm"]-2*p["fit_clearance_mm"])<.02,"Actual suspension root width clearance changed")
    require(abs(depth-p["upright_thickness_mm"]-2*p["fit_clearance_mm"])<.02,"Actual suspension root depth clearance changed")
    wall=p["receiver_wall_mm"]
    receiverwalls=[solid_intervals(meshes[bn],socket_z,[sx-width/2-wall-.1,0],[sx+width/2+wall+.1,0],wall,2),
        solid_intervals(meshes[bn],socket_z,[sx,-depth/2-wall-.1],[sx,depth/2+wall+.1],wall,2)]
    require(abs(meshes[un].extents[2]-p["upright_thickness_mm"])<.02,"Actual flat upright thickness changed")
    output={"upright_roots":witnesses,"actual_socket_width_depth_mm":[width,depth],"actual_receiver_walls":receiverwalls,
            "actual_upright_thickness_mm":float(meshes[un].extents[2])}
    if coupon:return output
    bridge=placed(solids["suspension-bridge"],rows["suspension-bridge"]);fixed=union([base,*uprights]);z=p["floor_mm"]+p["upper_seat_y_mm"]
    contact=[]
    for i,upright in enumerate(uprights):
        expected=(p["upper_shoulder_mm"]-p["tongue_width_mm"]-2*p["fit_clearance_mm"])*p["upright_thickness_mm"]
        contact.append({"index":i,"bearing":bearing_witness(upright,bridge,expected-.01,expected_contact_area_mm2=expected)})
    output["bridge_shoulders"]=contact
    require(abs(meshes["suspension-bridge"].extents[2]-p["bridge_mm"])<.02,"Actual bridge thickness changed")
    output["actual_bridge_thickness_mm"]=float(meshes["suspension-bridge"].extents[2])
    output["actual_base_floor"]=ray_floor(meshes[bn],0,p["base_depth_mm"]/2-8,p["floor_mm"]+.2,p["floor_mm"])
    output["bridge_withdrawal"]=insertion_witness(fixed,bridge,distances=(0,.2,5,20))
    dock=union([fixed,bridge]);tools=[];driver_rows=[]
    for f in rows["suspension-bridge"]["features"]:
        x=f["centre_x_mm"];axis=f["handle_axis_z_mm"]
        bar=cq.Solid.makeCylinder(f["handle_diameter_mm"]/2,f["handle_length_mm"],cq.Vector(x-f["handle_length_mm"]/2,0,axis),cq.Vector(1,0,0))
        stem=cyl(f["stem_diameter_mm"],f["stem_length_mm"],x,0,axis-f["stem_length_mm"])
        tool=bar.fuse(stem);tools.append(tool)
        tangent=directional_stop_witness(dock,tool,(0,0,-1),contact_kind="tangent")
        # Test both separated bearing strips. A single tangent elsewhere is insufficient.
        sides=[]
        for sign in (-1,1):
            strip=bridge.intersect(box((f["handle_length_mm"]-f["slot_width_mm"])/2-.2,4,p["bridge_mm"],
                x+sign*(f["handle_length_mm"]+f["slot_width_mm"])/4,0,z))
            gap=exact_distance(strip,bar);require(gap<1e-6,"T-handle lacks one actual tangent-bearing strip")
            sides.append({"side":sign,"actual_strip_area_mm2":strip.Volume()/p["bridge_mm"],"gap_mm":gap})
        throat=void_width(meshes["suspension-bridge"],p["bridge_mm"]/2,x,-5,half=p["driver_pitch_mm"]/2-.1)
        require(abs(throat-f["slot_width_mm"])<.02,"Actual T-handle throat changed")
        lifted=tool.translate((0,0,2))
        withdrawal=insertion_witness(dock,lifted,axis=(0,-1,0),distances=(0,5,20,50))
        driver_rows.append({"index":f["index"],"actual_throat_width_mm":throat,"two_tangent_strips":sides,
            "tangent_support":tangent,"lift_then_forward_withdrawal":withdrawal,
            "tip_above_floor_mm":axis-f["stem_length_mm"]-p["floor_mm"],
            "scope":"Circular cross-handle contact is a tangent line, not finite planar bearing area. Explicit cylindrical stem/crossbar, no shaped grip assumed."})
    neighbours=[]
    for a,b in itertools.combinations(range(len(tools)),2):
        gap=exact_distance(tools[a],tools[b]);require(gap>=p["minimum_handle_gap_mm"]-.01,"T-handle loaded neighbours collide")
        neighbours.append({"indices":[a,b],"actual_gap_mm":gap})
    output.update({"tools":driver_rows,"loaded_neighbours":neighbours,
        "stability":stability(meshes[bn],[("base",base.Center().toTuple()),("bridge",bridge.Center().toTuple()),*[(f"upright-{i}",u.Center().toTuple()) for i,u in enumerate(uprights)]],
                              [(f"T-handle-{i}",t.Center().toTuple()) for i,t in enumerate(tools)])})
    return output

def carousel(p,rows,meshes,solids,coupon=False):
    pre="coupon-" if coupon else "";bn=pre+"carousel-base";rn=pre+"carousel-rotor";cn=pre+"retaining-cap"
    base=placed(solids[bn],rows[bn]);rotor=placed(solids[rn],rows[rn]);cap=placed(solids[cn],rows[cn])
    bm=placed_mesh(meshes[bn],rows[bn]);rm=placed_mesh(meshes[rn],rows[rn]);cm=placed_mesh(meshes[cn],rows[cn])
    seat=p["base_floor_mm"]+p["bearing_rise_mm"]
    actual=planar_surface(bm,seat,1).intersection(planar_surface(rm,seat,-1))
    expected=math.pi*(p["bearing_outer_diameter_mm"]**2-p["bearing_inner_diameter_mm"]**2)/4
    require(abs(actual.area-expected)<expected*.001,"Actual mesh thrust annulus bearing differs")
    thrust=bearing_witness(base,rotor,expected-.01,expected_contact_area_mm2=expected)
    pinbearing=math.pi*(p["spindle_diameter_mm"]**2-p["bolt_hole_mm"]**2)/4
    capbearing=bearing_witness(base,cap,pinbearing-.01,expected_contact_area_mm2=pinbearing)
    radial=void_width(meshes[rn],p["hub_height_mm"]-.2,0,0,half=p["hub_diameter_mm"])-p["spindle_diameter_mm"]
    require(abs(radial/2-p["spindle_radial_clearance_mm"])<.02,"Actual spindle radial clearance differs")
    float_z=exact_distance(rotor,cap);expectedfloat=p["spindle_top_mm"]-seat-p["hub_height_mm"]
    require(abs(float_z-expectedfloat)<1e-6,"Actual retention float differs")
    no_overlap(base,rotor,"Base/rotor seated");no_overlap(cap,rotor,"Retaining cap/rotor seated")
    stop=rotor.translate((0,0,float_z));gap=exact_distance(cap,stop);require(gap<1e-6,"Cap lacks axial lift stop")
    penetration=float(cap.intersect(rotor.translate((0,0,float_z+.05))).Volume())
    require(penetration>0,"Rotor can pass retaining cap")
    no_overlap(cap,rotor.translate((0,0,float_z-.05)),"Rotor before positive cap stop")
    hw=p["hardware"];nut_z=p["nut_depth_mm"]-hw["nut_height_mm"]
    radius=hw["nut_af_mm"]/math.sqrt(3)
    nut=cq.Workplane("XY").polyline([(radius*math.cos(math.radians(30+60*i)),radius*math.sin(math.radians(30+60*i))) for i in range(6)]).close().extrude(hw["nut_height_mm"]).translate((0,0,nut_z)).val()
    nut=nut.cut(cyl(hw["screw_shank_diameter_mm"],hw["nut_height_mm"]+2,z=nut_z-1))
    no_overlap(base,nut,"Measured nut in underside recess")
    underside=directional_stop_witness(base,nut,(0,0,1),contact_kind="planar",minimum_contact_area_mm2=15)
    screw_top=p["spindle_top_mm"]+p["cap_mm"];tip=screw_top-hw["screw_underhead_length_mm"]
    screw=cyl(hw["screw_shank_diameter_mm"],hw["screw_underhead_length_mm"],z=tip).fuse(cyl(hw["screw_head_diameter_mm"],hw["screw_head_height_mm"],z=screw_top))
    no_overlap(union([base,rotor,cap]),screw,"Measured retaining screw")
    engagement=max(0,min(screw_top,p["nut_depth_mm"])-max(tip,nut_z))
    require(engagement>=2,"Configured screw misses useful nut engagement")
    screwhead=bearing_witness(cap,screw,math.pi*(hw["screw_head_diameter_mm"]**2-p["bolt_hole_mm"]**2)/4-.01)
    output={"actual_thrust_contact_mm2":actual.area,"thrust_bearing":thrust,"cap_spindle_bearing":capbearing,
        "actual_spindle_radial_clearance_mm":radial/2,
        "positive_retention":{"axial_float_mm":float_z,"actual_cap_stop_gap_mm":gap,"lift_beyond_stop_intersection_mm3":penetration,
            "radial_capture_overlap_mm":(p["cap_diameter_mm"]-p["spindle_diameter_mm"]-radial)/2},
        "hardware":{"nut_underside_backing":underside,"screw_head_bearing":screwhead,"geometric_screw_nut_axial_overlap_mm":engagement,
            "screw_withdrawal":insertion_witness(union([base,rotor,cap]),screw,distances=(0,1,10,30)),
            "scope":"Measured unthreaded clearance envelopes and seating faces. Screw/nut are purchased metal hardware, not printed. No thread fit, tightening torque or tensile qualification."}}
    output["actual_structural_witnesses"]={
        "base_plate":ray_floor(meshes[bn],(p["bearing_outer_diameter_mm"]+5)/2 if coupon else p["base_diameter_mm"]/2-5,0,p["base_floor_mm"]+.2,p["base_floor_mm"]),
        "rotor_plate":ray_floor(meshes[rn],0,30,p["rotor_mm"]+.2,p["rotor_mm"]),
        "hollow_spindle_wall":solid_intervals(meshes[bn],p["spindle_top_mm"]-.2,[-p["spindle_diameter_mm"]/2-.1,0],[p["spindle_diameter_mm"]/2+.1,0],(p["spindle_diameter_mm"]-p["bolt_hole_mm"])/2,2),
        "actual_nut_roof":boundary_metrics(planar_surface(meshes[bn],p["nut_depth_mm"],-1),"Actual nut backing rim",1.3)}
    if coupon:return output
    tools=[];results=[]
    for f in rows[rn]["features"]:
        x,y=f["centre_xy_mm"];z=seat+f["seat_z_mm"]
        tool=cyl(f["stem_diameter_mm"],f["stem_length_mm"],x,y,z-f["stem_length_mm"])
        tool=tool.fuse(cyl(f["flange_diameter_mm"],f["flange_thickness_mm"],x,y,z))
        tool=tool.fuse(cyl(f["body_diameter_mm"],f["body_height_mm"],x,y,z+f["flange_thickness_mm"]))
        expected=math.pi*(f["flange_diameter_mm"]**2-f["pocket_diameter_mm"]**2)/4
        bearing=bearing_witness(rotor,tool,expected-.02,expected_contact_area_mm2=expected)
        width=void_width(meshes[rn],f["seat_z_mm"]-.1,x,y,half=f["seat_outer_diameter_mm"])
        floor=ray_floor(meshes[rn],x,y,p["pod_top_mm"]-.1,p["pocket_floor_mm"])
        require(abs(width-f["pocket_diameter_mm"])<.025,"Actual collet bore differs")
        rim=(f["seat_outer_diameter_mm"]-width)/2;require(rim>=3.2-.02,"Actual pod structural rim too narrow")
        results.append({"index":f["index"],"actual_pocket_width_mm":width,"actual_pod_rim_mm":rim,
            "actual_floor":floor,"bearing":bearing,"withdrawal":insertion_witness(union([base,rotor,cap]),tool,distances=(0,1,10,40)),
            "scope":"Measured cylindrical flange/body/stem envelope. Support only the declared noncritical flange, never a precision taper."})
        tools.append(tool)
    fixed=union([base,cap]);rotation=[]
    for angle in range(0,360,30):
        moving=rotor.rotate((0,0,0),(0,0,1),angle)
        row={"angle_deg":angle,"rotor_intersection_mm3":no_overlap(fixed,moving,"Rotated rotor/fixed body"),"tool_gaps_mm":[]}
        for tool in tools:
            moved=tool.rotate((0,0,0),(0,0,1),angle);no_overlap(fixed,moved,"Rotated contents/fixed body")
            row["tool_gaps_mm"].append(exact_distance(fixed,moved))
        rotation.append(row)
    neighbours=[{"indices":[i,j],"actual_gap_mm":exact_distance(a,b)} for (i,a),(j,b) in itertools.combinations(enumerate(tools),2)]
    require(min(q["actual_gap_mm"] for q in neighbours)>=p["minimum_collet_gap_mm"]-.01,"Actual neighbouring contents lose access")
    output.update({"tools":results,"rotated_loaded_samples":rotation,"neighbours":neighbours,
        "stability":stability(meshes[bn],[("base",base.Center().toTuple()),("rotor",rotor.Center().toTuple()),("cap",cap.Center().toTuple())],[(f"collet-{i}",t.Center().toTuple()) for i,t in enumerate(tools)]),
        "motion_scope":"12 actual STEP rotation samples of rotor and each loaded envelope against fixed base/cap; neighbouring tools also compared. Axisymmetric fixed spindle/cap and uniform bearing annulus. No printed bearing friction or wear qualification."})
    return output

def file_guard(p,rows,meshes,solids,coupon=False):
    pre="coupon-" if coupon else "";bn=pre+"guard-body";en=pre+"guard-extension";kn=pre+"guard-key"
    base=placed(solids[bn],rows[bn]);extension=placed(solids[en],rows[en]);key=placed(solids[kn],rows[kn])
    bm=placed_mesh(meshes[bn],rows[bn]);km=placed_mesh(meshes[kn],rows[kn]);em=placed_mesh(meshes[en],rows[en])
    keyz=float(km.bounds[0,2]);keytop=float(km.bounds[1,2]);keyx=rows[kn]["metadata"]["assembly_poses"][0]["translate_mm"][0]
    body_bearing=planar_surface(bm,keyz,1).intersection(planar_surface(km,keyz,-1))
    patches=polys(body_bearing);require(len(patches)==2,"Key requires two separated outside body bearing lands")
    require(min(q.area for q in patches)>=p["key_width_mm"]*p["wall_mm"]-.02,"An outside key bearing land is incomplete")
    keybearing=bearing_witness(base,key,2*p["key_width_mm"]*p["wall_mm"]-.01)
    stopbearing=bearing_witness(key,extension,p["key_width_mm"]*(p["blade_thickness_mm"]+2*p["blade_clearance_mm"]+2*p["wall_mm"])-.01)
    no_overlap(base,extension,"Telescoping shells")
    keytravel=meshes[bn].extents[1]+p["key_head_depth_mm"]+10
    withdrawal=insertion_witness(union([base,extension]),key,axis=(0,-1,0),distances=(0,.2,2,5,keytravel/2,keytravel))
    collision=base.intersect(extension.translate((0,0,-.05))).Volume()
    require(collision<1e-5,"Outer shell itself pinches extension before key bears")
    iw=p["blade_width_mm"]+2*p["blade_clearance_mm"];id_=p["blade_thickness_mm"]+2*p["blade_clearance_mm"]
    width=void_width(meshes[en],2,0,0,half=iw)
    depth=void_width(meshes[en],2,0,0,half=id_,axis="y")
    require(abs(width-iw)<.02 and abs(depth-id_)<.02,"Actual projected blade channel differs")
    blade_clear=keyx-p["key_width_mm"]/2-iw/2
    require(blade_clear>=3.2,"Key intrudes into protected blade channel")
    # Actual complete material intervals on four walls, away from the offset key spine.
    shell_z=1 if coupon else p["extension_length_mm"]-1
    walls=solid_intervals(meshes[en],shell_z,[0,-id_/2-p["wall_mm"]-.1],[0,id_/2+p["wall_mm"]+.1],p["wall_mm"],2)
    output={"actual_projected_blade_channel_mm":[width,depth],"actual_main_tube_walls":walls,
        "key_to_protected_channel_side_gap_mm":blade_clear,"outside_body_lands_mm2":[float(q.area) for q in patches],
        "key_on_two_body_lands":keybearing,"extension_on_key_stop":stopbearing,"key_withdrawal":withdrawal,
        "retention_scope":"Gravity stop via two body lands and a separate extension window ceiling. Key is manually removable, with no snap latch or transport retention. Remove the tool and support the extension before key withdrawal."}
    if coupon:return output
    main_depth=id_+2*p["wall_mm"]
    outside_depth=main_depth+2*p["fit_clearance_mm"]+2*p["wall_mm"]
    output["actual_outer_body_walls"]=solid_intervals(meshes[bn],p["outer_height_mm"]-2,[0,-outside_depth/2-.1],[0,outside_depth/2+.1],p["wall_mm"],2)
    output["actual_body_floor"]=ray_floor(meshes[bn],0,0,p["outer_floor_mm"]+.2,p["outer_floor_mm"])
    local=p["extension_heights_mm"][p["selected_extension_index"]]-(keyz+p["key_height_mm"])
    main_width=iw+2*p["wall_mm"]
    output["actual_key_spine_side_lands"]=solid_intervals(meshes[en],local+p["key_height_mm"]/2,[main_width/2,0],[main_width/2+p["key_spine_mm"],0],3.2,2)
    settings=[];key_z=p["outer_height_mm"]-p["key_from_top_mm"]
    for height in p["extension_heights_mm"]:
        moved=pose_shape(solids[en],{"rotate_xyz_deg":[180,0,0],"translate_mm":[0,0,height]})
        no_overlap(base,moved,"Retained length setting")
        bear=bearing_witness(key,moved,p["key_width_mm"]*(id_+2*p["wall_mm"])-.01)
        settings.append({"mouth_z_mm":height,"actual_lower_end_z_mm":float(moved.BoundingBox().zmin),
            "overlap_mm":p["outer_height_mm"]-float(moved.BoundingBox().zmin),"bearing":bear,
            "maximum_admitted_blade_length_mm":height-p["outer_floor_mm"]-p["minimum_tip_gap_mm"],
            "key_removed_extension_withdrawal":insertion_witness(base,moved,distances=(0,.2,20,p["extension_length_mm"]+20))})
    top=p["extension_heights_mm"][p["selected_extension_index"]]
    blade=box(p["blade_width_mm"],p["blade_thickness_mm"],p["blade_length_mm"],z=top-p["blade_length_mm"])
    shoulder=box(p["handle_bearing_width_mm"],p["handle_bearing_depth_mm"],p["handle_shoulder_height_mm"],z=top)
    handle=cyl(p["handle_diameter_mm"],p["handle_height_mm"],z=top+p["handle_shoulder_height_mm"])
    tool=union([blade,shoulder,handle]);fixed=union([base,extension,key]);no_overlap(fixed,tool,"Assumed file envelope")
    expected=p["handle_bearing_width_mm"]*p["handle_bearing_depth_mm"]-iw*id_
    contact=bearing_witness(extension,tool,expected-.01,expected_contact_area_mm2=expected)
    output.update({"retained_settings":settings,"handle_shoulder_bearing":contact,
        "actual_blade_to_floor_mm":float(blade.BoundingBox().zmin)-p["outer_floor_mm"],
        "tool_withdrawal":insertion_witness(fixed,tool,distances=(0,1,20,p["blade_length_mm"]+20)),
        "key_to_tool_gap_mm":exact_distance(key,tool),
        "stability":stability(meshes[bn],[("body",base.Center().toTuple()),("extension",extension.Center().toTuple()),("key",key.Center().toTuple())],[("assumed file",tool.Center().toTuple())]),
        "scope":"Conservative rectangular blade and flat handle-shoulder envelope; user must measure the actual blade/handle transition. No bare tang tool, carrying latch, seal, impact or sharp-tool safety certification."})
    return output

def validate(variant,p,directory):
    manifest=json.loads((directory/"exports.json").read_text());rows={r["name"]:r for r in manifest["parts"]}
    meshes={n:load_mesh(directory/r["stl"]) for n,r in rows.items()}
    solids={n:imported(directory,r) for n,r in rows.items()}
    checks={n:exposed_and_sections(meshes[n],r) for n,r in rows.items()}
    if variant=="graduated-spanner-gallery":mechanisms=spanners(p,rows,meshes,solids)
    elif variant=="t-handle-suspension-dock":mechanisms=suspension(p,rows,meshes,solids)
    elif variant=="turntable-collet-carousel":mechanisms=carousel(p,rows,meshes,solids)
    elif variant=="indexed-file-guard":mechanisms=file_guard(p,rows,meshes,solids)
    elif variant=="mechanism-fit-coupons":mechanisms={"carousel":carousel(p["carousel"],rows,meshes,solids,True),
         "suspension":suspension(p["suspension"],rows,meshes,solids,True),"guard":file_guard(p["guard"],rows,meshes,solids,True)}
    else:raise ValueError("Unknown family variant")
    return {"status":"PASS","family":"tool-handling-systems","variant":variant,
        "parts":checks,"mechanisms":mechanisms,"evidence":{"source":"Actual final STL and independently imported final STEP","stl_sha256":{n:sha256(directory/r["stl"]) for n,r in rows.items()},"step_sha256":{n:sha256(directory/r["step"]) for n,r in rows.items()}},
        "limitations":["No physical prints, fitted hardware, load testing or wear testing.","All instrument/tool envelopes are editable assumptions requiring measurement.","Finite sectional and displacement witnesses do not establish a global minimum-thickness or continuous-motion theorem.","Slicer evidence is separate; these receipts alone do not qualify a print."],
        "disposition":"Experimental / Draft / HOLD; unprinted"}
