#!/usr/bin/env python3
"""Measure actual tool-dock STL faces, layer sections, fit and projected mouths.

The 1.3 mm gate uses final exported boundaries: notch, well, tilted projection,
entrance lofts and exit tapers. This is not a global all-surface wall proof, a
slicer qualification, a strength rating, or a physical print result.
"""
from __future__ import annotations
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
import numpy as np
from shapely.geometry import Point, Polygon, LineString, box
from shapely.affinity import translate
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from fablib import load_mesh, planar_surface, require, section_polygons

def polygons(value):
    if value.geom_type=="Polygon":return [value]
    return [p for p in value.geoms if p.geom_type=="Polygon"]

def exposed_horizontal_heights(mesh):
    """Discover every upward horizontal face in the actual mesh.

    Do not rely on a design's manually listed tier heights: that omitted a
    real 0.67 mm foot ledge in the initial splayed-rail implementation.
    """
    mask=(mesh.face_normals[:,2]>1-1e-6)&(np.ptp(mesh.triangles[:,:,2],axis=1)<2e-5)
    return sorted(set([0.0,*np.round(mesh.triangles_center[mask,2],5).tolist()]))

def exposed_face_checks(mesh,minimum,name):
    faces=[]
    for z in exposed_horizontal_heights(mesh):
        material=polygons(planar_surface(mesh,z,-1 if z==0 else 1))
        metrics=section_metrics(material,minimum)
        assert_metrics(metrics,minimum,f"{name} actual face z={z}")
        faces.append({"z_mm":z,**metrics})
    return faces

def section_metrics(parts,minimum):
    holes=[];rim=[];components=[]
    for poly in parts:
        require(poly.is_valid and poly.area>0,"Invalid or empty material polygon")
        hs=[Polygon(ring) for ring in poly.interiors]
        require(all(poly.exterior.distance(h)>1e-7 for h in hs),"Pocket opens into exterior")
        require(all(a.disjoint(b) for a,b in itertools.combinations(hs,2)),"Merged/intersecting pocket loops")
        if hs:rim.extend(poly.exterior.distance(h) for h in hs)
        holes.extend(hs)
        eroded=poly.buffer(-minimum/2)
        components.append(0 if eroded.is_empty else len(polygons(eroded)))
    gaps=[a.distance(b) for a,b in itertools.combinations(holes,2)]
    return {"material_components":len(parts),"holes":len(holes),
            "minimum_hole_to_hole_mm":float(min(gaps)) if gaps else None,
            "minimum_hole_to_outer_boundary_mm":float(min(rim)) if rim else None,
            "components_after_half_limit_erosion":components,
            "solid_area_mm2":float(sum(p.area for p in parts))}

def assert_metrics(metrics,minimum,label):
    for key in ("minimum_hole_to_hole_mm","minimum_hole_to_outer_boundary_mm"):
        if metrics[key] is not None:
            require(metrics[key]>=minimum-.002,f"{label}: {key}={metrics[key]:.6f} < {minimum}")
    require(all(n==1 for n in metrics["components_after_half_limit_erosion"]),
            f"{label}: face/section fragments after {minimum/2} mm erosion")

def hole_at(parts,point):
    hs=[Polygon(h) for p in parts for h in p.interiors]
    require(bool(hs),f"No holes near expected centre {point}")
    match=min(hs,key=lambda h:np.linalg.norm(np.asarray(h.centroid.coords[0])-point))
    error=float(np.linalg.norm(np.asarray(match.centroid.coords[0])-point))
    require(error<.025,f"Pocket centre missing/moved by {error:.5f} mm at {point}")
    return match,error

def expected_centre(f,z):
    centre=np.asarray(f["centre_floor_xy_mm"],dtype=float)
    if f["kind"]=="hex":
        u=np.asarray(f["direction_xy"],dtype=float);u/=np.linalg.norm(u)
        centre=centre+(z-f["floor_z_mm"])*math.tan(math.radians(f["angle_degrees"]))*u
    return centre

def corrected_hex_widths(hole,f):
    u=np.asarray(f["direction_xy"],dtype=float);u/=np.linalg.norm(u)
    inv=np.eye(2)+(math.cos(math.radians(f["angle_degrees"]))-1)*np.outer(u,u)
    points=np.asarray(hole.exterior.coords)@inv.T
    angles=np.radians(np.arange(3)*60+f["roll_degrees"]-30)
    normals=np.column_stack([np.cos(angles),np.sin(angles)])
    return np.ptp(points@normals.T,axis=0)

def circle_widths(hole):
    coords=np.asarray(hole.exterior.coords)
    a=np.radians(np.arange(0,180,10));normals=np.column_stack([np.cos(a),np.sin(a)])
    return np.ptp(coords@normals.T,axis=0)

def feature_checks(mesh,features,sections):
    rows=[]
    for index,f in enumerate(features):
        z0=f["floor_z_mm"]+1.0
        z1=f["top_z_mm"]-f["chamfer_height_mm"]-1.0
        require(z1-z0>2,"Insufficient straight shaft length for independent tilt measurement")
        at=[]
        for z in (z0,z1):
            hole,error=hole_at(sections(z),expected_centre(f,z))
            if f["kind"]=="hex":
                widths=corrected_hex_widths(hole,f);target=f["af_mm"]
                require(np.max(np.abs(widths-target))<.01,f"Pocket {index}: normal AF changed")
            else:
                widths=circle_widths(hole);target=f["diameter_mm"]
                require(np.max(np.abs(widths-target))<.025,f"Pocket {index}: drill bore changed")
            at.append({"z_mm":z,"centre_xy_mm":list(hole.centroid.coords[0]),
                       "measured_widths_mm":widths.tolist(),"maximum_width_error_mm":float(np.max(np.abs(widths-target))),
                       "centre_error_mm":error})
        delta=np.asarray(at[1]["centre_xy_mm"])-at[0]["centre_xy_mm"]
        tilt=math.degrees(math.atan2(float(np.linalg.norm(delta)),z1-z0))
        require(abs(tilt-abs(f["angle_degrees"]))<.01,f"Pocket {index}: tilt differs from specified axis")
        top=polygons(planar_surface(mesh,f["top_z_mm"],1))
        mouth,error=hole_at(top,expected_centre(f,f["top_z_mm"]))
        if f["kind"]=="hex":
            mouthwidths=corrected_hex_widths(mouth,f);target=f["mouth_af_mm"]
            require(np.max(np.abs(mouthwidths-target))<.012,f"Pocket {index}: final union/chamfer mouth differs")
        else:
            mouthwidths=circle_widths(mouth);target=f["diameter_mm"]+2*f["chamfer_height_mm"]
            require(np.max(np.abs(mouthwidths-target))<.025,f"Pocket {index}: round mouth differs")
        row={"index":index,"kind":f["kind"],"shaft_sections":at,
             "measured_axis_tilt_degrees":tilt,"maximum_axis_tilt_error_degrees":abs(tilt-abs(f["angle_degrees"])),
             "mouth_area_mm2":float(mouth.area),"mouth_xy_bounds_mm":list(mouth.bounds),
             "mouth_corrected_widths_mm":mouthwidths.tolist(),"mouth_width_error_mm":float(np.max(np.abs(mouthwidths-target)))}
        if f["kind"]=="hex":
            bottom=polygons(planar_surface(mesh,0,-1))
            exitpoly,error=hole_at(bottom,expected_centre(f,0))
            widths=corrected_hex_widths(exitpoly,f)
            require(np.max(np.abs(widths-f["exit_af_mm"]))<.012,"Exit has changed or merged")
            row["exit_corrected_af_mm"]=widths.tolist()
        else:
            x,y=f["centre_floor_xy_mm"]
            loc,_,_=mesh.ray.intersects_location([[x,y,f["top_z_mm"]+2]],[[0,0,-1]],multiple_hits=True)
            require(len(loc)>=2,"Blind bore does not have a closed floor")
            actual=float(max(loc[:,2]))
            require(abs(actual-f["floor_z_mm"])<.01,"Blind bore floor too thin or wrong depth")
            row["measured_blind_floor_mm"]=actual
        rows.append(row)
    return rows

def axis_segment(f,extension_mm):
    top=np.r_[expected_centre(f,f["top_z_mm"]),f["top_z_mm"]]
    if f["kind"]=="hex":
        u=np.asarray(f["direction_xy"],float);u/=np.linalg.norm(u)
        angle=math.radians(f["angle_degrees"])
        direction=np.array([u[0]*math.sin(angle),u[1]*math.sin(angle),math.cos(angle)])
        radius=6.35/math.sqrt(3)
    else:
        direction=np.array([0,0,1]);radius=f["nominal_shank_mm"]/2
    return top,top+extension_mm*direction,radius

def segment_distance(a,b,c,d):
    u=b-a;v=d-c;w=a-c
    A=np.array([[np.dot(u,u),-np.dot(u,v)],[-np.dot(u,v),np.dot(v,v)]])
    rhs=np.array([-np.dot(u,w),np.dot(v,w)])
    candidates=[]
    if abs(np.linalg.det(A))>1e-8:
        st=np.linalg.solve(A,rhs)
        if np.all(st>=0) and np.all(st<=1):candidates.append(st)
    for s in (0.,1.):
        t=float(np.clip(np.dot(v,w+s*u)/np.dot(v,v),0,1));candidates.append((s,t))
    for t in (0.,1.):
        s=float(np.clip(np.dot(u,t*v-w)/np.dot(u,u),0,1));candidates.append((s,t))
    return min(float(np.linalg.norm(w+s*u-t*v)) for s,t in candidates)

def access_checks(features):
    if len(features)<2:return None
    ext=60.0;segs=[axis_segment(f,ext) for f in features]
    clearance=min(segment_distance(a,b,c,d)-r-s for (a,b,r),(c,d,s) in itertools.combinations(segs,2))
    require(clearance>0,"Assumed straight tool envelopes interfere above the dock")
    return {"exposed_axis_length_checked_mm":ext,"minimum_between_assumed_tool_envelopes_mm":clearance,
            "hex_assumption":"Straight nominal 6.35 mm AF hex envelope; circumscribed cylinder 7.332 mm diameter",
            "round_assumption":"Straight nominal shank diameter; larger cutter heads not included",
            "scope":"Mutual straight insertion/removal envelopes only; fingertips, bulky heads and tipping remain physical checks"}

def normalise_inspection_mesh(mesh,metadata):
    transform=metadata.get("inspection_transform")
    if transform:
        require(transform["rotate_x_degrees"]==180,"Unsupported inspection transform")
        matrix=np.diag([1.,-1.,-1.,1.])
        matrix[2,3]=transform["translate_z_mm"]
        mesh.apply_transform(matrix)
    return mesh

def loaded_screen(mesh,features):
    """Explicit illustrative load scenario, not inferred material or a rating."""
    if not features:return None
    support=planar_surface(mesh,0,-1).convex_hull
    # Effective bulk density includes an assumed sparse interior. Actual print
    # mass must replace this value before treating the result as a load check.
    assumed_density=.30
    body_mass=float(mesh.volume)*assumed_density/1000
    tool_mass=25.0
    centres=np.asarray([(a+b)/2 for a,b,r in [axis_segment(f,60) for f in features]])
    combined=(mesh.center_mass*body_mass+centres.sum(axis=0)*tool_mass)/(body_mass+len(features)*tool_mass)
    point=Point(combined[:2])
    return {"assumed_effective_print_density_g_per_cm3":assumed_density,
            "assumed_empty_print_mass_g":body_mass,"assumed_tool_mass_each_g":tool_mass,
            "assumed_exposed_tool_length_mm":60,"occupied_positions":len(features),
            "combined_com_mm":combined.tolist(),"projected_com_inside_support":bool(support.covers(point)),
            "static_margin_mm":float(support.boundary.distance(point)),
            "scope":"Illustrative all-pockets-filled homogeneous-body/point-tool scenario only. No force, acceleration, friction, creep or strength rating; replace assumed mass with actual slice/print mass."}

def analyse_part(directory,row,minimum):
    mesh=normalise_inspection_mesh(load_mesh(directory/row["stl"]),row["metadata"])
    meta=row["metadata"];features=meta.get("pockets",[])
    faces=exposed_face_checks(mesh,minimum,row["name"])
    if not features:
        return {"name":row["name"],"status":"PASS",
                "mesh_sha256":hashlib.sha256((directory/row["stl"]).read_bytes()).hexdigest(),
                "exact_exported_planar_faces":faces,
                "scope":"Common geometry, all automatically discovered horizontal exposed faces, and separate interface checks; no hex-pocket AF claim"}
    cache={}
    def sections(z):
        key=round(float(z),7)
        if key not in cache:cache[key]=section_polygons(mesh,float(z))
        return cache[key]
    maxz=float(mesh.bounds[1,2]);heights=sorted(set([*meta.get("section_z_mm",[0,maxz]),*[f["z_mm"] for f in faces]]))
    special=[0,maxz,*heights]
    for f in features:
        special.extend([f["floor_z_mm"],f["top_z_mm"]-f["chamfer_height_mm"]])
        if f["kind"]=="hex":special.append(f["floor_z_mm"]-f["exit_taper_height_mm"])
    zs=set(np.arange(.12,maxz,.24).round(7).tolist())
    for z in special:
        for delta in (-.05,-.001,.001,.05):
            zz=round(z+delta,7)
            if 0<zz<maxz:zs.add(zz)
    measured=[]
    for z in sorted(zs):
        metrics=section_metrics(sections(z),minimum)
        assert_metrics(metrics,minimum,f"{row['name']} z={z}")
        expected=sum((f["kind"]=="hex" or z>f["floor_z_mm"]) and z<f["top_z_mm"] for f in features)
        require(metrics["holes"]>=expected,f"{row['name']}: pocket merged or broke through at z={z}")
        measured.append({"z_mm":z,**metrics})
    checks=feature_checks(mesh,features,sections);allmetrics=measured+faces
    return {"name":row["name"],"status":"PASS",
            "mesh_sha256":hashlib.sha256((directory/row["stl"]).read_bytes()).hexdigest(),
            "inspection_transform":meta.get("inspection_transform"),
            "minimum_required_inplane_ligament_mm":minimum,
            "minimum_measured_hole_to_hole_mm":min((r["minimum_hole_to_hole_mm"] for r in allmetrics if r["minimum_hole_to_hole_mm"] is not None),default=None),
            "minimum_measured_hole_to_exterior_mm":min((r["minimum_hole_to_outer_boundary_mm"] for r in allmetrics if r["minimum_hole_to_outer_boundary_mm"] is not None),default=None),
            "exact_exported_planar_faces":faces,"sampled_section_count":len(measured),"sampled_sections":measured,
            "functional_pocket_checks":checks,"insertion_envelopes":access_checks(features),
            "illustrative_loaded_stability":None if meta.get("coupon") else loaded_screen(mesh,features),
            "wall_scope":"Final mesh opening boundaries, exact exposed horizontal faces and 0.24 mm sections plus critical neighbours; not a global all-surface thickness proof"}

def line_lengths(geometry):
    if geometry.is_empty:return []
    if geometry.geom_type=="LineString":return [float(geometry.length)]
    return [x for g in geometry.geoms for x in line_lengths(g)]

def interface_checks(variant,p,directory,exports):
    rows={r["name"]:r for r in exports["parts"]}
    if variant=="fit-coupons":
        male=load_mesh(directory/rows["key-fit-male"]["stl"])
        receiver=load_mesh(directory/rows["key-fit-receiver"]["stl"])
        key=unary_union(section_polygons(male,4))
        material=unary_union(section_polygons(receiver,3))
        checks=[]
        for i,gap in enumerate(p["key_clearances_per_side_mm"]):
            x=(i-(len(p["key_clearances_per_side_mm"])-1)/2)*22
            placed=translate(key,xoff=x)
            require(placed.intersection(material).area<1e-6,"Coupon male collides with receiver")
            measured=float(placed.distance(material))
            require(abs(measured-gap)<.012,"Coupon clearance ladder differs from requested fit")
            checks.append({"index":i,"requested_clearance_per_side_mm":gap,"measured_clearance_mm":measured})
        upright=load_mesh(directory/rows["dense-ligament-coupon"]["stl"])
        inverted=normalise_inspection_mesh(load_mesh(directory/rows["dense-ligament-coupon-face-down"]["stl"]),
                                           rows["dense-ligament-coupon-face-down"]["metadata"])
        differences=[]
        for z in (.02,1.59,1.61,3.19,3.21,7,14.39,14.41,15.18):
            if z>=upright.bounds[1,2]:continue
            a=unary_union(section_polygons(upright,z));b=unary_union(section_polygons(inverted,z))
            error=float(a.symmetric_difference(b).area)
            require(error<.002,"Face-down coupon is not geometry-identical after declared rotation")
            differences.append({"upright_z_mm":z,"symmetric_difference_area_mm2":error})
        return {"status":"PASS","key_clearance_ladder":checks,"face_down_coupon_equivalence":differences,
                "scope":"Actual mesh interfaces and effect-plate orientation equivalence; finish and printed fit remain pending"}
    if variant!="keyed-bit-cassette":return None
    insert=load_mesh(directory/rows["cassette"]["stl"]);dock=load_mesh(directory/rows["dock"]["stl"])
    assembly=rows["dock"]["metadata"]["assembly"]
    floor=float(assembly["cassette_seating_z_mm"]);gap=float(assembly["clearance_per_side_mm"])
    require(abs(gap-p["dock_clearance_per_side_mm"])<1e-8,"Dock gap snapshot mismatch")
    # Clearance and collision tests alone cannot establish gravity seating.
    # Check actual opposing planar triangles at the declared assembly pose.
    tolerance=2e-5
    bottom_z=float(insert.bounds[0,2])
    floor_mask=(dock.face_normals[:,2]>1-1e-6)&(np.max(np.abs(dock.triangles[:,:,2]-floor),axis=1)<tolerance)
    require(bool(np.any(floor_mask)),"Declared cassette pose has no matching dock floor")
    actual_floor_z=float(np.median(dock.triangles_center[floor_mask,2]))
    vertical_gap=bottom_z+floor-actual_floor_z
    require(abs(vertical_gap)<tolerance,"Cassette bottom floats above or penetrates its dock floor")
    bottom_surface=planar_surface(insert,bottom_z,-1)
    floor_surface=planar_surface(dock,actual_floor_z,1)
    contact=bottom_surface.intersection(floor_surface)
    unsupported=float(bottom_surface.difference(floor_surface).area)
    require(contact.area>1 and unsupported<.002,"Cassette nominal bottom lacks full geometric floor support")
    contact_hull=contact.convex_hull;com=Point(insert.center_mass[:2])
    require(contact_hull.covers(com),"Empty cassette COM projects outside its actual contact hull")
    gravity={"status":"PASS","cassette_bottom_world_z_mm":bottom_z+floor,
             "actual_dock_floor_z_mm":actual_floor_z,"vertical_gap_mm":vertical_gap,
             "contact_tolerance_mm":tolerance,"cassette_bottom_area_mm2":float(bottom_surface.area),
             "actual_contact_area_mm2":float(contact.area),"unsupported_bottom_area_mm2":unsupported,
             "contact_fraction":float(contact.area/bottom_surface.area),
             "empty_cassette_com_inside_contact_hull":True,
             "empty_com_to_contact_hull_edge_mm":float(contact_hull.boundary.distance(com)),
             "scope":"Actual assembled mesh surface contact; empty homogeneous-solid COM only. Warpage, friction and loaded stability remain physical checks."}
    sampled=[]
    for dz in (.02,p["dock_rail_height_mm"]/2,p["dock_rail_height_mm"]-.02):
        a=unary_union(section_polygons(insert,dz));b=unary_union(section_polygons(dock,floor+dz))
        overlap=float(a.intersection(b).area);clearance=float(a.distance(b))
        require(overlap<1e-6,"Keyed cassette collides with its dock")
        require(clearance>=gap-.015,"Actual key/nest gap is smaller than claimed")
        sampled.append({"assembly_z_mm":floor+dz,"overlap_area_mm2":overlap,"minimum_clearance_mm":clearance})
    for lift in (1,3,p["dock_rail_height_mm"]+.02):
        if lift>=p["dock_rail_height_mm"]:continue
        for local in (.02,(p["dock_rail_height_mm"]-lift)/2):
            a=unary_union(section_polygons(insert,local));b=unary_union(section_polygons(dock,floor+lift+local))
            require(a.intersection(b).area<1e-6,"Cassette binds during vertical lift")
    base=unary_union(section_polygons(dock,floor/2))
    stride=assembly["adjacent_dock_translation_mm"]
    neighbour=translate(base,xoff=stride[0],yoff=stride[1])
    overlap=float(base.intersection(neighbour).area)
    require(overlap<1e-5,"Adjacent dock dovetails have positive collision area")
    dw=stride[0]-p["join_depth_mm"]-p["dock_wall_mm"]
    tongue=base.intersection(box(dw/2+.001,-1000,dw/2+p["join_depth_mm"]+1,1000))
    clearance=float(tongue.distance(neighbour))
    require(clearance>=gap-.015,"Dovetail normal clearance pinches below requested gap")
    upper=unary_union(section_polygons(dock,floor+p["dock_rail_height_mm"]/2))
    widths=line_lengths(upper.intersection(LineString([(-1000,0),(1000,0)])))
    require(len(widths)==2 and min(widths)>=p["dock_wall_mm"]-.015,"Dock side wall differs from structural target")
    keywallx=-dw/2-p["dock_wall_mm"]+gap-.01
    connector_walls=line_lengths(base.intersection(LineString([(keywallx,-1000),(keywallx,1000)])))
    require(len(connector_walls)==2 and min(connector_walls)>=2.4-.015,"Female connector rim is thinner than 2.4 mm")
    return {"status":"PASS","cassette_translation_mm":[0,0,floor],"cassette_seating_and_lift_sections":sampled,
            "gravity_contact":gravity,
            "adjacent_dock_translation_mm":stride,"dovetail_collision_area_mm2":overlap,
            "dovetail_measured_normal_clearance_mm":clearance,
            "measured_dock_side_wall_mm":widths,"measured_female_connector_rim_mm":connector_walls,
            "scope":"Actual STL assembly sections; constant-Z plan dovetails checked at mid-thickness. Printed fit remains pending."}

def analyse(variant,params,directory):
    directory=Path(directory);exports=json.loads((directory/"exports.json").read_text())
    require(exports["parameters"]==params,"Export parameter snapshot differs from requested parameters")
    minimum=float(params.get("minimum_surface_ligament_mm",1.3))
    require(minimum>=1.3,"Do not weaken exposed surface requirement")
    results=[analyse_part(directory,row,minimum) for row in exports["parts"]]
    interfaces=interface_checks(variant,params,directory,exports)
    return {"status":"PASS","variant":variant,
            "scope":"Independent mesh pocket geometry, interfaces and insertion screening; slicing and physical fit separate",
            "parts":results,"interfaces":interfaces,"physical_fit":"PENDING",
            "slicer_qualification":"NOT_CLAIMED_BY_THIS_VALIDATOR"}

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant");parser.add_argument("--directory",type=Path)
    args=parser.parse_args();source=Path(__file__).parent/args.variant;directory=args.directory or source
    result=analyse(args.variant,json.loads((source/"params.json").read_text()),directory)
    (directory/"family-validation.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({"status":result["status"],"parts":[r["name"] for r in result["parts"]]},indent=2))
