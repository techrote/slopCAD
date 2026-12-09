"""Independent exported-STL sections and imported-STEP fit/contact witnesses.
Finite sections are scoped measurements, not a global minimum-wall proof.
Assumed tool envelopes are deliberately explicit; physical fit is unqualified.
"""
from __future__ import annotations
import hashlib,itertools,json,math,sys
from pathlib import Path
import cadquery as cq
import numpy as np
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely.affinity import scale
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from fablib import require,load_mesh,planar_surface,section_polygons
from fab2lib import pose_shape,pose_matrix,bearing_witness,insertion_witness,horizontal_contact_area,exact_distance

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def polys(g):
    if g.is_empty:return []
    if g.geom_type=="Polygon":return [g]
    return [p for p in g.geoms if p.geom_type=="Polygon"]
def lines(g):
    if g.is_empty:return []
    if g.geom_type=="LineString":return [g]
    return [x for x in g.geoms if x.geom_type=="LineString"]
def shape_box(w,d,h,x=0,y=0,z=0):
    return cq.Workplane("XY").box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()
def section(mesh,z):return unary_union(section_polygons(mesh,float(z)))
def first_pose(row):
    poses=row["metadata"].get("assembly_poses",[])
    require(len(poses)==1,"Mechanical witness expects one declared pose per unique part")
    return poses[0]
def posed_mesh(mesh,row):
    result=mesh.copy();result.apply_transform(pose_matrix(first_pose(row)));return result
def imported(directory,row):
    value=cq.importers.importStep(str(directory/row["step"])).val()
    require(len(value.Solids())==1,"Assembly witness requires one imported STEP solid")
    return value

def face_levels(mesh):
    mask=(mesh.face_normals[:,2]>1-1e-6)&(np.ptp(mesh.triangles[:,:,2],axis=1)<2e-5)
    return sorted(set([0.,*np.round(mesh.triangles_center[mask,2],5).tolist()]))

def metrics(g,minimum,label):
    pp=polys(g);require(bool(pp),label+": no material")
    holes=[];rims=[];cores=[]
    for p in pp:
        require(p.is_valid and p.area>0,label+": invalid material polygon")
        hh=[Polygon(r) for r in p.interiors];holes+=hh
        rims += [p.exterior.distance(h) for h in hh]
        eroded=p.buffer(-minimum/2)
        cores.append(len(polys(eroded)))
    gaps=[a.distance(b) for a,b in itertools.combinations(holes,2)]
    require(all(n==1 for n in cores),label+": exposed material loses/splits its 0.65 mm offset core")
    require(not rims or min(rims)>=minimum-.01,label+": opening-to-exterior ligament below minimum")
    require(not gaps or min(gaps)>=minimum-.01,label+": opening-to-opening ligament below minimum")
    return {"components":len(pp),"holes":len(holes),"solid_area_mm2":float(sum(p.area for p in pp)),
        "minimum_hole_to_exterior_mm":float(min(rims)) if rims else None,
        "minimum_hole_to_hole_mm":float(min(gaps)) if gaps else None,"eroded_core_components":cores}

def exposed_checks(mesh,row):
    faces=[]
    for z in face_levels(mesh):
        faces.append({"z_mm":z,**metrics(planar_surface(mesh,z,-1 if z==0 else 1),1.3,row["name"]+f" face Z={z}")})
    maxz=float(mesh.bounds[1,2]);critical=set(row["metadata"].get("critical_z_mm",[]))|set(face_levels(mesh))
    levels=set(np.arange(.3,maxz,.6).round(5).tolist())
    for z in critical:
        for dz in (-.05,-.001,.001,.05):
            if 0<z+dz<maxz:levels.add(round(z+dz,6))
    samples=[]
    for z in sorted(levels):
        samples.append({"z_mm":z,**metrics(section(mesh,z),1.3,row["name"]+f" section Z={z}")})
    return {"status":"PASS","exact_horizontal_faces":faces,"horizontal_sections":samples,
        "minimum_exposed_feature_mm":1.3,
        "scope":"All upward planar faces plus bed face; 0.6 mm sections and neighbours of declared/discovered transitions. Offset-core and complete boundary distances; not a global wall theorem."}

def void_width(mesh,z,x,y,half):
    material=section(mesh,z)
    line=LineString([(x-half,y),(x+half,y)])
    empty=line.difference(material)
    found=[s for s in lines(empty) if s.distance(Point(x,y))<1e-5]
    require(len(found)==1,f"No unique open passage at {(x,y,z)}")
    bounds=found[0].bounds
    require(bounds[0]>x-half+.001 and bounds[2]<x+half-.001,"Opening lost a retaining side")
    return float(bounds[2]-bounds[0]),list(bounds)

def floor_probe(mesh,x,y,probe_z,expected):
    origin=np.array([[x,y,probe_z]])
    require(not mesh.contains(origin)[0],"Floor probe starts inside solid material")
    hit,_,_=mesh.ray.intersects_location(origin,[[0,0,-1]],multiple_hits=True)
    require(len(hit)>=2,"No closed material below floor probe")
    z=float(max(hit[:,2]))
    require(abs(z-expected)<.02,f"Actual floor {z:.5f} differs from {expected}")
    return {"xy_mm":[x,y],"probe_z_mm":probe_z,"measured_floor_z_mm":z}

def no_overlap(fixed,moving,label):
    v=float(fixed.intersect(moving).Volume())
    require(v<1e-5,f"{label}: envelope intersects actual exported solid by {v:.6f} mm3")
    return v

def post_checks(mesh,solid,features):
    results=[]
    for f in features:
        x,y=f["centre_xy_mm"];z=f["shaft_floor_z_mm"]+.4
        islands=polys(section(mesh,z))
        found=[p for p in islands if p.covers(Point(x,y))]
        require(len(found)==1,"Storage post centre is absent")
        bounds=found[0].bounds;widths=[bounds[2]-bounds[0],bounds[3]-bounds[1]]
        require(max(abs(v-f["post_af_mm"]) for v in widths)<.015,"Actual storage post AF differs")
        out={"actual_post_af_xy_mm":widths,"shaft_sample_z_mm":z,"centre_xy_mm":[x,y]}
        if f["kind"]=="socket_post":
            seat=f["shaft_floor_z_mm"]
            faces=polys(planar_surface(mesh,seat,1))
            boss=min(faces,key=lambda p:p.centroid.distance(Point(x,y)))
            holes=[Polygon(h) for h in boss.interiors]
            require(len(holes)==1,"Socket boss must expose one post root boundary")
            rim=boss.exterior.distance(holes[0])
            require(rim>=2.4-.015,"Actual socket bearing rim below 2.4 mm")
            proxy=cq.Solid.makeCylinder(f["outer_diameter_mm"]/2,f["socket_height_mm"],cq.Vector(x,y,seat))
            proxy=proxy.cut(shape_box(f["drive_hole_af_mm"],f["drive_hole_af_mm"],f["drive_depth_mm"]+.001,x,y,seat-.001))
            overlap=no_overlap(solid,proxy,"Assumed socket")
            area,_=horizontal_contact_area(solid,proxy)
            expected=math.pi*f["bearing_diameter_mm"]**2/4-f["drive_hole_af_mm"]**2
            require(area>=expected-.01 and area>30,"Assumed socket lacks annular bearing support")
            out.update({"measured_bearing_rim_mm":rim,"assumed_socket_contact_area_mm2":area,
                "minimum_total_drive_clearance_mm":f["drive_hole_af_mm"]-max(widths),
                "assumed_socket_intersection_mm3":overlap,
                "withdrawal":insertion_witness(solid,proxy,distances=(0,1,f["post_height_mm"]+2)),
                "tool_scope":"Explicit cylindrical socket envelope with square drive recess, not manufacturer geometry."})
        results.append(out)
    return results

def plier_checks(mesh,solid,features,p):
    result=[]
    for f in features:
        x=f["centre_x_mm"];y=f["body_y_mm"];z=f["body_support_z_mm"]
        width,bounds=void_width(mesh,z-.05,x,f["body_front_y_mm"]+.5,p["lane_pitch_mm"]/2-.1)
        require(abs(width-f["throat_width_mm"])<.015,"Open plier throat changed")
        bodyheight=f.get("body_height_mm",14)
        neck=shape_box(f["tip_width_mm"],f["head_length_mm"]+f["body_bearing_length_mm"]/2,
            f["underbody_drop_mm"]+bodyheight,x,y-f["head_length_mm"]/2+f["body_bearing_length_mm"]/4,z-f["underbody_drop_mm"])
        shoulder=(f["body_bearing_width_mm"]-f["neck_width_mm"])/2
        proxy=neck
        for sign in (-1,1):
            sx=x+sign*(f["neck_width_mm"]/2+shoulder/2)
            proxy=proxy.fuse(shape_box(shoulder,f["body_bearing_length_mm"],bodyheight,sx,y,z))
            hx=x+sign*f["handle_center_spacing_mm"]/2
            start=y+f["body_bearing_length_mm"]/2
            end=y+f["overall_length_mm"]-f["head_length_mm"]
            handle=cq.Solid.makeCylinder(f["handle_diameter_mm"]/2,end-start,
                cq.Vector(hx,start,f["handle_support_z_mm"]+f["handle_diameter_mm"]/2),cq.Vector(0,1,0))
            proxy=proxy.fuse(handle)
        no_overlap(solid,proxy,"Assumed closed pliers")
        area,_=horizontal_contact_area(solid,proxy)
        required=(f["body_bearing_width_mm"]-width)*f["body_bearing_length_mm"]
        require(area>=required-.05,"Plier hinge shoulders have insufficient measured bearing")
        handle_seats=[]
        for sign in (-1,1):
            hx=x+sign*f["handle_center_spacing_mm"]/2
            handle_seats.append(floor_probe(mesh,hx,f["handle_y_mm"],f["handle_support_z_mm"]+.1,f["handle_support_z_mm"]))
        tip_floor=floor_probe(mesh,x,y-f["head_length_mm"]+.5,z-f["underbody_drop_mm"]-.1,p["floor_mm"])
        window=f["finger_window_xy_bounds_mm"]
        actual=void_width(mesh,p["floor_mm"]/2,x,(window[1]+window[3])/2,p["lane_pitch_mm"]/2-.1)[0]
        require(actual>=p["finger_window_width_mm"]-.02,"Plier lifting window is obstructed")
        result.append({"actual_throat_width_mm":width,"throat_probe_bounds_mm":bounds,
            "assumed_hinge_contact_area_mm2":area,"actual_lifting_window_width_mm":actual,
            "actual_handle_supports":handle_seats,
            "tip_floor":tip_floor,"tip_vertical_clearance_mm":z-f["underbody_drop_mm"]-tip_floor["measured_floor_z_mm"],
            "withdrawal":insertion_witness(solid,proxy,distances=(0,1,8,30)),
            "scope":"Closed-tool bounding head/shoulders and circular handles with measured support datums. Actual hinge/handle shapes must be measured."})
    return result

def l_key_proxy(f,travel=0):
    x=f["centre_x_mm"];d=f["across_corners_envelope_mm"];r=d/2;floor=f["floor_mm"];bend=f["outer_bend_radius_mm"]
    # The rectangular bend bound intentionally encloses unknown manufacturer bend shapes.
    corner=shape_box(d,bend+r+travel,bend+r,x,(bend-r-travel)/2,floor)
    vertical=cq.Solid.makeCylinder(r,f["long_leg_mm"]-bend,cq.Vector(x,0,floor+bend))
    if travel:
        vertical=vertical.fuse(cq.Solid.makeCylinder(r,f["long_leg_mm"]-bend,cq.Vector(x,-travel,floor+bend)))
        vertical=vertical.fuse(shape_box(d,travel,f["long_leg_mm"]-bend,x,-travel/2,floor+bend))
    horizontal=cq.Solid.makeCylinder(r,f["short_leg_mm"]-bend+travel,
        cq.Vector(x,bend-travel,floor+r),cq.Vector(0,1,0))
    return corner.fuse(vertical).fuse(horizontal)

def l_key_checks(mesh,solid,features):
    rows=[];material_sections=[]
    z=features[0]["comb_top_mm"]-.05
    for y in (features[0]["comb_front_y_mm"]+.02,-1.,0.):
        cross=LineString([(mesh.bounds[0,0]-.1,y),(mesh.bounds[1,0]+.1,y)])
        material=lines(section(mesh,z).intersection(cross))
        require(len(material)==len(features)+1,"L-key comb section lost a finger or exterior boundary")
        widths=[r.length for r in material]
        require(min(widths)>=3.2-.02,"Actual L-key comb finger below 3.2 mm")
        material_sections.append({"z_mm":z,"y_mm":y,"actual_solid_interval_widths_mm":widths})
    for f in features:
        x=f["centre_x_mm"];z=f["comb_top_mm"]-.05
        widths=[]
        for y in (f["comb_front_y_mm"]+.02,-1.,0.):
            w,b=void_width(mesh,z,x,y,8.5)
            require(w>=f["slot_width_mm"]-.02,"L-key projected entry throat pinches tool")
            widths.append({"y_mm":y,"actual_width_mm":w,"bounds_mm":b})
        proxy=l_key_proxy(f)
        no_overlap(solid,proxy,"Assumed L-key envelope")
        travel=f["short_leg_mm"]+15
        swept=l_key_proxy(f,travel)
        collision=no_overlap(solid,swept,"Continuous forward L-key withdrawal envelope")
        peak=f["bend_clearance_roof_peak_z_mm"];rear=f["bend_clearance_end_y_mm"]-.02
        origin=np.array([[x,rear,peak+.001]])
        require(not mesh.contains(origin)[0],"L-key bend roof overlaps the actual cantilever")
        hit,_,_=mesh.ray.intersects_location(origin,[[0,0,1]],multiple_hits=True)
        require(len(hit)>=2,"Actual comb underside is missing above bend clearance")
        underside=float(min(hit[:,2]));gap=underside-peak
        require(gap>=2.4-.02,"Actual bend-to-cantilever separation below 2.4 mm")
        rows.append({"entry_sections":widths,"floor":floor_probe(mesh,x,f["short_leg_mm"]-1,f["floor_mm"]+.2,f["floor_mm"]),
            "bend_transition":{"probe_xy_mm":[x,rear],"clearance_roof_peak_z_mm":peak,
                "actual_cantilever_underside_z_mm":underside,"actual_vertical_separation_mm":gap},
            "continuous_withdrawal_mm":travel,"swept_intersection_mm3":collision,
            "scope":"Continuous -Y sweep of conservative round-leg plus rectangular-bend envelope; ball ends/coatings require measurement."})
    rows[0]["complete_comb_material_sections"]=material_sections
    return rows

def xz_section(mesh,y=0):
    rotated=mesh.copy()
    matrix=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],float)
    rotated.apply_transform(matrix)
    return scale(section(rotated,y),xfact=1,yfact=-1,origin=(0,0))

def side_edges(g,window):
    out=[]
    for p in polys(g):
        for ring in [p.exterior,*p.interiors]:
            coords=list(ring.coords)
            for a,b in zip(coords,coords[1:]):
                if abs(a[1]-b[1])>1e-6:
                    out.extend(lines(LineString([a,b]).intersection(window)))
    return out

def assembly_pair(directory,rows,meshes,base_name,moving_name,bearing_z,axis,travel,clearance=None):
    base=rows[base_name];moving=rows[moving_name]
    fixed_step=pose_shape(imported(directory,base),first_pose(base))
    moving_step=pose_shape(imported(directory,moving),first_pose(moving))
    fixed_mesh=posed_mesh(meshes[base_name],base);moving_mesh=posed_mesh(meshes[moving_name],moving)
    down=planar_surface(moving_mesh,bearing_z,-1);up=planar_surface(fixed_mesh,bearing_z,1)
    actual=down.intersection(up);uncovered=down.difference(up).area
    require(actual.area>0 and uncovered<.02,"Declared bearing patches are not fully seated")
    point=Point(moving_mesh.center_mass[:2]);hull=actual.convex_hull
    require(hull.covers(point),"Moving component COM is outside its actual contact hull")
    exact=bearing_witness(fixed_step,moving_step,max(1,down.area*.998),expected_contact_area_mm2=down.area)
    path=insertion_witness(fixed_step,moving_step,axis=axis,distances=travel)
    result={"status":"PASS","base":base_name,"moving":moving_name,"base_pose":first_pose(base),"moving_pose":first_pose(moving),
        "actual_mesh_bearing_area_mm2":actual.area,"declared_mesh_bearing_patch_mm2":down.area,"uncovered_bearing_area_mm2":uncovered,
        "moving_com_inside_contact_hull":True,"moving_com_margin_mm":hull.boundary.distance(point),
        "exact_step_bearing":exact,"withdrawal":path}
    if clearance is not None:
        a=xz_section(fixed_mesh);b=xz_section(moving_mesh);meta=base["metadata"]
        roof=moving["metadata"].get("roof_underside_z_mm",moving["metadata"]["cover_pose_z_mm"]-3)
        measured=[]
        centres=meta["rail_centres_x_mm"]
        if base_name=="track-fit-receiver":centres=[centres[1]]
        for x in centres:
            window=box(x-5,bearing_z,x+5,roof-.05)
            edges_a=side_edges(a,window);edges_b=side_edges(b,window)
            require(bool(edges_a) and bool(edges_b),"Missing actual track profile edges")
            gap=min(e.distance(k) for e in edges_a for k in edges_b)
            require(gap>=clearance-.025,"Actual cover flank clearance below declared value")
            measured.append({"rail_centre_x_mm":x,"measured_normal_side_clearance_mm":gap})
        result["track_flanks"]=measured
    return result

def vault_checks(mesh,solid,cover_mesh,cover_step,row,p):
    results=[]
    for f in row["features"]:
        x=f["centre_x_mm"];axis=f["axis_z_mm"];tail=f["tail_y_mm"]
        rear=tail-(f["overall_length_mm"]-f["head_length_mm"]);front=tail-f["overall_length_mm"]
        shank=cq.Solid.makeCylinder(f["shank_diameter_mm"]/2,tail-rear,cq.Vector(x,rear,axis),cq.Vector(0,1,0))
        head=cq.Solid.makeCylinder(f["head_diameter_mm"]/2,rear-front,cq.Vector(x,front,axis),cq.Vector(0,1,0))
        tool=shank.fuse(head)
        no_overlap(solid,tool,"Assumed cutter in V rests");no_overlap(cover_step,tool,"Cutter head/closed cover")
        apexes=[];lands=[]
        for y in f["support_y_mm"]:
            half=f["shank_diameter_mm"]/2+p["support_side_mm"]
            topface=planar_surface(mesh,axis+.5,1)
            intervals=lines(topface.intersection(LineString([(x-half-.01,y),(x+half+.01,y)])))
            require(len(intervals)==2,"V rest lost one of its actual top lands")
            widths=[r.length for r in intervals]
            require(min(widths)>=2.4-.02,"Actual V-rest top land below 2.4 mm")
            lands.append({"support_y_mm":y,"actual_top_land_widths_mm":widths})
            for dx in (-.2,.2):
                hit,_,_=mesh.ray.intersects_location([[x+dx,y,axis+10]],[[0,0,-1]],multiple_hits=True)
                require(len(hit)>=2,"V support probe has no solid")
                apex=float(max(hit[:,2]))-abs(dx)
                require(abs(apex-f["v_apex_z_mm"])<.02,"Actual V support apex changed")
                apexes.append(apex)
        hy=(front+rear)/2
        floor=floor_probe(mesh,x,hy,axis-f["head_diameter_mm"]/2-.1,p["floor_mm"])
        hit,_,_=cover_mesh.ray.intersects_location([[x,hy,1000]],[[0,0,-1]],multiple_hits=True)
        require(len(hit)>=2,"Closed cover is missing above cutter head")
        underside=float(min(hit[:,2]));headgap=underside-axis-f["head_diameter_mm"]/2
        require(headgap>=p["head_roof_clearance_mm"]-.02,"Actual head-to-cover gap below target")
        results.append({"measured_v_apex_z_mm":apexes,"actual_v_top_lands":lands,
            "head_floor":floor,"actual_head_to_roof_gap_mm":headgap,
            "withdrawal_cover_removed":insertion_witness(solid,tool,distances=(0,1,5,25)),
            "scope":"Cylindrical bounding head/shank and flat end planes; no manufacturer cutter shape assumption."})
    # Measure the two actual walls left beside each female dovetail at many heights.
    walls=[]
    for x in row["metadata"]["rail_centres_x_mm"]:
        for z in np.arange(row["metadata"]["track_bearing_z_mm"]+.03,row["metadata"]["roof_underside_z_mm"]-p["track_clearance_mm"]-.03,.4):
            g=section(mesh,z)
            line=LineString([(x-p["rail_wall_mm"]/2-.01,0),(x+p["rail_wall_mm"]/2+.01,0)])
            intervals=lines(g.intersection(line))
            require(len(intervals)==2,"Vault groove lost a remaining side wall")
            lengths=[q.length for q in intervals]
            require(min(lengths)>=2.4-.02,"Actual vault groove remaining wall below 2.4 mm")
            walls.append({"rail_x_mm":x,"z_mm":float(z),"remaining_wall_widths_mm":lengths})
    bed=planar_surface(mesh,0,-1)
    projected=unary_union([Polygon(t[:,:2]) for t in mesh.triangles
                          if abs(np.cross(t[1,:2]-t[0,:2],t[2,:2]-t[0,:2]))>1e-8])
    overhang=projected.difference(bed.buffer(.005)).area
    require(overhang<.01,"Vault wall footprint extends beyond its actual bed support")
    return {"tools":results,"groove_remaining_walls":walls,
        "wall_footprint":{"bed_area_mm2":bed.area,"projected_area_mm2":projected.area,
            "projected_area_outside_bed_buffer_mm2":overhang,"boundary_tolerance_mm":.005}}

def stability(mesh,features,kind):
    if not features:return None
    support=planar_surface(mesh,0,-1).convex_hull
    bodymass=float(mesh.volume)*.30/1000
    points=[];masses=[]
    for f in features:
        if kind=="socket_cassette":
            point=[*f["centre_xy_mm"],f["shaft_floor_z_mm"]+f["socket_height_mm"]/2]
        elif kind=="plier_rack":
            point=[f["centre_x_mm"],f["body_y_mm"]+(f["overall_length_mm"]/2-f["head_length_mm"]),f["body_support_z_mm"]+8]
        elif kind=="l_key_dock":
            point=[f["centre_x_mm"],f["short_leg_mm"]/4,f["floor_mm"]+f["long_leg_mm"]/2]
        elif kind=="cutter_vault":
            point=[f["centre_x_mm"],f["tail_y_mm"]-f["overall_length_mm"]/2,f["axis_z_mm"]]
        else:return None
        points.append(point);masses.append(f["assumed_mass_g"])
    combined=(mesh.center_mass*bodymass+(np.asarray(points)*np.asarray(masses)[:,None]).sum(axis=0))/(bodymass+sum(masses))
    point=Point(combined[:2])
    require(support.covers(point),"Illustrative loaded centre of mass lies outside support footprint")
    return {"assumed_print_bulk_density_g_per_cm3":.30,"assumed_print_mass_g":bodymass,
        "assumed_tool_masses_g":masses,"combined_com_mm":combined.tolist(),"margin_mm":support.boundary.distance(point),
        "scope":"Illustrative all-positions-loaded static screen; no infill-dependent strength, creep, impact, friction or partial-load rating."}

def analyse(variant,params,directory):
    manifest=json.loads((directory/"exports.json").read_text());rows={r["name"]:r for r in manifest["parts"]}
    meshes={}
    for name,row in rows.items():
        require(sha(directory/row["stl"])==row["stl_sha256"],"Changed STL before family check")
        require(sha(directory/row["step"])==row["step_sha256"],"Changed STEP before family check")
        meshes[name]=load_mesh(directory/row["stl"])
    receipts=[]
    for name,row in rows.items():
        mesh=meshes[name];meta=row["metadata"];kind=meta["fixture_kind"]
        r={"name":name,"status":"PASS","stl_sha256":row["stl_sha256"],"step_sha256":row["step_sha256"],
           "exposed_geometry":exposed_checks(mesh,row),"functional_checks":None}
        features=row.get("features",[])
        if kind in ("socket_cassette","post_fit_coupon"):r["functional_checks"]=post_checks(mesh,imported(directory,row),features)
        elif kind=="plier_rack":r["functional_checks"]=plier_checks(mesh,imported(directory,row),features,params)
        elif kind=="l_key_dock":r["functional_checks"]=l_key_checks(mesh,imported(directory,row),features)
        elif kind=="plier_yoke_coupon":
            z=float(mesh.bounds[1,2])-.05
            width,b=void_width(mesh,z,0,-5,15)
            require(abs(width-meta["throat_mm"])<.015,"Plier coupon throat changed")
            r["functional_checks"]={"actual_throat_mm":width,"probe_bounds_mm":b}
        r["illustrative_loaded_screen"]=stability(mesh,features,kind)
        receipts.append(r)
    assemblies=[]
    if variant=="socket-post-cassette":
        floor=rows["socket-nest"]["metadata"]["cassette_seating_z_mm"]
        assemblies.append(assembly_pair(directory,rows,meshes,"socket-nest","socket-cassette",floor,(0,0,1),(0,.5,2,5,12)))
    if variant=="rotary-cutter-vault":
        base=rows["cutter-vault"];cover=rows["sliding-cover"];meta=base["metadata"]
        cm=posed_mesh(meshes["sliding-cover"],cover);cs=pose_shape(imported(directory,cover),first_pose(cover))
        assemblies.append(assembly_pair(directory,rows,meshes,"cutter-vault","sliding-cover",meta["track_bearing_z_mm"],
            (0,-1,0),(0,.5,2,8,20,50,meta["cover_travel_to_clear_mm"]),params["track_clearance_mm"]))
        next(r for r in receipts if r["name"]=="cutter-vault")["functional_checks"]=vault_checks(meshes["cutter-vault"],imported(directory,base),cm,cs,base,params)
    if variant=="fit-coupons":
        meta=rows["track-fit-receiver"]["metadata"]
        assemblies.append(assembly_pair(directory,rows,meshes,"track-fit-receiver","track-fit-slider",
            meta["track_bearing_z_mm"],(0,-1,0),(0,.5,3,15,35),params["track_section"]["clearances_mm"][1]))
    return {"status":"PASS","family":"tool-access-systems","variant":variant,"parts":receipts,"assemblies":assemblies,
        "scope":"Actual exported-mesh faces/openings and imported-STEP assumptions, seating and withdrawal. Tool envelopes, load screens and printability remain provisional pending real tool measurements and prints."}
