"""Independent final-mesh/STEP measurements for Bench Service Systems.

Topology, kernel validity and triangle self-intersection are separate common
gates. These checks measure final functional sections, pose actual exports,
require real gravity stops, and test lifted negatives. Finite probes do not
certify every possible parameter setting, printed fit, flow or strength.
"""
from __future__ import annotations
import hashlib
import html
import itertools
import json
import math
from pathlib import Path
import cadquery as cq
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, MultiPoint
from shapely.ops import unary_union
from fablib import require,load_mesh,planar_surface
from fab2lib import pose_shape,pose_matrix,bearing_witness,insertion_witness,horizontal_faces


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def section(mesh,coordinate,axis=2):
    normal=np.zeros(3);normal[axis]=1;origin=np.zeros(3);origin[axis]=coordinate
    path=mesh.section(plane_normal=normal,plane_origin=origin)
    require(path is not None,f"No mesh section on axis {axis} at {coordinate}")
    uv=[i for i in range(3) if i!=axis]
    rings=[Polygon(np.asarray(loop)[:,uv]) for loop in path.discrete if len(loop)>=4]
    require(rings and all(p.is_valid and p.area>1e-8 for p in rings),"Invalid mesh section loops")
    rings.sort(key=lambda p:p.area,reverse=True);parents=[]
    for i,ring in enumerate(rings):
        containers=[j for j,outer in enumerate(rings[:i]) if outer.contains(ring.representative_point())]
        parents.append(min(containers,key=lambda j:rings[j].area) if containers else None)
    def depth(i):
        n=0
        while parents[i] is not None:n+=1;i=parents[i]
        return n
    values=[]
    for i,p in enumerate(rings):
        if depth(i)%2==0:
            q=Polygon(p.exterior,[h.exterior.coords for j,h in enumerate(rings) if parents[j]==i])
            require(q.is_valid,"Invalid filled section polygon");values.append(q)
    return values


def holes(polygons):
    return [Polygon(r) for p in polygons for r in p.interiors]


def intervals(mesh,z,axis,fixed):
    shape=unary_union(section(mesh,z));b=mesh.bounds
    points=[(b[0,0]-2,fixed),(b[1,0]+2,fixed)] if axis==0 else [(fixed,b[0,1]-2),(fixed,b[1,1]+2)]
    value=shape.intersection(LineString(points))
    parts=list(value.geoms) if hasattr(value,"geoms") else [value];rows=[]
    for item in parts:
        if item.geom_type=="LineString" and item.length>1e-5:
            coords=np.asarray(item.coords)[:,axis];rows.append([float(coords.min()),float(coords.max())])
    require(rows,"Measured section line misses all material")
    return sorted(rows)


def ray_column(mesh,xy):
    origin=np.array([[xy[0],xy[1],mesh.bounds[1,2]+2]])
    locations,_,_=mesh.ray.intersects_location(origin,np.array([[0.,0.,-1.]]),multiple_hits=True)
    zs=sorted(set(round(float(p[2]),6) for p in locations))
    require(len(zs)==2 and abs(zs[0])<.002,f"Expected one solid floor column at {xy}: {zs}")
    return {"xy_mm":[float(v) for v in xy],"bottom_z_mm":zs[0],"top_z_mm":zs[1],"thickness_mm":zs[1]-zs[0]}


def rim_metrics(polygons):
    material=unary_union(polygons);rims=[];voids=[];webs=[]
    for p in polygons:
        for ring in p.interiors:
            hole=Polygon(ring);voids.append(hole);rims.append(float(p.exterior.distance(hole)))
    for a,b in itertools.combinations(voids,2):
        connector=shapely.shortest_line(a,b)
        require(connector.length>1e-6,"Actual void boundaries touch")
        if material.buffer(2e-5).covers(connector):webs.append(float(connector.length))
    return {"solid_regions":len(polygons),"closed_voids":len(voids),
            "minimum_closed_void_wall_mm":min(rims) if rims else None,
            "minimum_intervoid_solid_web_mm":min(webs) if webs else None,
            "material_area_mm2":float(material.area)}


def sampled_rims(mesh,minimum,zs):
    values=[]
    for z in sorted(set(round(float(z),6) for z in zs if mesh.bounds[0,2]<z<mesh.bounds[1,2])):
        r=rim_metrics(section(mesh,z));r["z_mm"]=z
        for key in ("minimum_closed_void_wall_mm","minimum_intervoid_solid_web_mm"):
            if r[key] is not None:require(r[key]>=minimum-.025,f"{key}={r[key]:.4f} below {minimum} at {z}")
        values.append(r)
    require(values,"No wall measurement samples")
    return {"required_mm":minimum,"samples":values,
            "scope":"Final-mesh in-plane closed-void distances; open mouths and all-surface normal thickness need separate checks"}


def moved_mesh(mesh,where):
    result=mesh.copy();result.apply_transform(pose_matrix(where));return result


def bearing_with_hull(fixed,moving,minimum,expected=None):
    result=bearing_witness(fixed,moving,minimum,expected);points=[]
    for za,fa in horizontal_faces(fixed,1):
        for zb,fb in horizontal_faces(moving,-1):
            if abs(za-zb)<1e-6:
                common=fa.intersect(fb)
                for face in common.Faces():
                    if face.Area()>1e-7:
                        vertices,_=face.tessellate(.01,.08);points.extend((v.x,v.y) for v in vertices)
    require(points,"No actual bearing footprint points")
    hull=MultiPoint(points).convex_hull;centre=moving.Center();point=Point(centre.x,centre.y)
    require(hull.contains(point),"Unloaded rigid part centre of mass is outside its bearing support hull")
    margin=float(hull.boundary.distance(point));require(margin>.001,"Part balances on its bearing hull edge")
    result.update(unloaded_contact_hull_margin_mm=margin,
                  support_hull_scope="Convex hull of actual contact patches; appropriate to a rigid axle bridging two supports",
                  centre_of_mass_xy_mm=[float(centre.x),float(centre.y)])
    return result


def bottom_area(shape):
    values=horizontal_faces(shape,-1);z=min(a for a,_ in values)
    return sum(float(f.Area()) for a,f in values if abs(a-z)<1e-6)


def fit_measure(base,moving,z,nominal):
    candidates=holes(section(base,z));require(candidates,"No closed socket at the fit-measurement height")
    outline=Polygon(max(section(moving,z),key=lambda p:p.area).exterior)
    cavity=min(candidates,key=lambda h:h.centroid.distance(outline.centroid))
    require(cavity.contains(outline),"Final posed mesh does not fit its complete socket")
    clearance=float(cavity.exterior.distance(outline.exterior))
    require(abs(clearance-nominal)<.015,f"Actual full-profile fit {clearance} differs from {nominal}")
    return {"measured_minimum_xy_clearance_mm_per_side":clearance,"nominal_mm_per_side":nominal,
            "z_mm":z,"insert_profile_area_mm2":float(outline.area),"socket_profile_area_mm2":float(cavity.area)}


def write_sections(directory,name,mesh,specs):
    panels=[]
    for i,(axis,value) in enumerate(specs[:4]):
        polygons=section(mesh,value,axis);shape=unary_union(polygons)
        xmin,ymin,xmax,ymax=shape.bounds;scale=min(540/(xmax-xmin),260/(ymax-ymin))
        x=(i%2)*600;y=60+(i//2)*330
        ox=x+300-scale*(xmin+xmax)/2;oy=y+180+scale*(ymin+ymax)/2
        paths=[]
        for poly in polygons:
            commands=[]
            for ring in [poly.exterior,*poly.interiors]:
                commands.append("M "+" L ".join(f"{ox+scale*a:.3f},{oy-scale*b:.3f}" for a,b in ring.coords)+" Z")
            paths.append(f'<path d="{" ".join(commands)}" fill="#66858c" stroke="#203b45" stroke-width=".8" fill-rule="evenodd"/>')
        panels.append(f'<text x="{x+20}" y="{y+25}" font-size="18">Final STL section: {"XYZ"[axis]}={value:.3f} mm</text>'+"".join(paths))
    text=('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="750" viewBox="0 0 1200 750">'
          '<rect width="1200" height="750" fill="#f7f8f6"/><g font-family="sans-serif" fill="#203b45">'
          f'<text x="20" y="30" font-size="23">{html.escape(name)} — exported geometry sections</text>'
          '<text x="20" y="52" font-size="14">Independent panel scales; no photograph or physical-print claim.</text>'
          +"".join(panels)+'</g></svg>')
    (directory/(name+"-sections.svg")).write_text(text)


def _pan_checks(mesh,solid,p,y_translation=0,coupon=False):
    tip=p["spout_end_y"]+y_translation
    slope=p["rear_floor_rise"]/(p["rear_y"]-p["wall"]-p["spout_end_y"])
    ys=[tip+3,p["throat_start_y"]+y_translation-3]
    if not coupon:ys += [p["funnel_start_y"]+y_translation+4,20+y_translation,p["rear_y"]-p["wall"]-12+y_translation]
    floors=[]
    for y in ys:
        row=ray_column(mesh,(0,y));expected=p["floor"]+slope*(y-tip)
        require(abs(row["thickness_mm"]-expected)<.025,"Actual pour floor differs from its continuous slope")
        require(row["thickness_mm"]>=p["floor"]-.02,"Pour floor is thinner than the front-floor target")
        floors.append(row)
    rows=[]
    for y in ys:
        floor=p["floor"]+slope*(y-tip);z=floor+2
        material=intervals(mesh,z,0,y)
        require(len(material)==2,"Pour corridor must remain one open central route between two cheeks")
        widths=[b-a for a,b in material]
        require(min(widths)>=p["wall"]-.03,"Final pour cheek is too narrow")
        gap=material[1][0]-material[0][1]
        require(gap>=p["throat_width"]-.02,"A complete cut or rib narrowed the pour route")
        if y<=p["throat_start_y"]+y_translation:
            require(abs(gap-p["throat_width"])<.02,"Actual straight pour throat width differs from the parameter")
        rows.append({"y_mm":y,"z_mm":z,"solid_side_widths_mm":widths,"clear_route_width_mm":gap})
    if not coupon:
        strips=intervals(mesh,p["height"]-.002,1,0)
        rear=max(strips,key=lambda ab:ab[1]);rear_width=rear[1]-rear[0]
        require(rear_width>=p["wall"]-.025,"Final top rear retaining rim is too thin")
    else:rear_width=None
    probes=[];radius=p["assessment_item_diameter"]/2
    for y in ys:
        z=p["floor"]+slope*(y-tip)+radius+.4
        sphere=cq.Solid.makeSphere(radius,cq.Vector(0,y,z))
        overlap=float(solid.intersect(sphere).Volume());require(overlap<1e-6,"Assessed item envelope collides along the centre pour route")
        probes.append({"centre_mm":[0,y,z],"diameter_mm":2*radius,"intersection_mm3":overlap})
    return {"floor_columns":floors,"measured_floor_slope":slope,"open_throat_and_cheeks":rows,
            "top_rear_rim_width_mm":rear_width,"sampled_item_envelope_probes":probes,
            "scope":"Sampled exported floors/open-route sections and exact envelope collisions; flow, jams and every-surface thickness remain untested"}


def _spool_checks(meshes,solids,entries,p,coupon=False):
    base_name="axle-seat-section" if coupon else "spool-cradle-base"
    axle_name="axle-test-bar" if coupon else "spool-axle"
    keeper_name="axle-test-keeper" if coupon else "spool-keeper"
    base=solids[base_name];axle=pose_shape(solids[axle_name],entries[axle_name]["metadata"]["assembly_poses"][0])
    cross=max(section(meshes[axle_name],0,0),key=lambda x:x.area)
    bounds=cross.bounds;measured_af=[bounds[2]-bounds[0],bounds[3]-bounds[1]]
    require(max(abs(v-p["axle_af"]) for v in measured_af)<.02,"Axle final normal section AF mismatch")
    bottom_segments=cross.intersection(LineString([(bounds[0]-1,.0001),(bounds[2]+1,.0001)]))
    flat_width=float(bottom_segments.length)-.0002
    expected_contacts=(1 if coupon else 2)*p["tower_thickness"]*flat_width
    bearing=bearing_with_hull(base,axle,expected_contacts-.01,expected_contacts-.001)
    require(abs(bearing["contact_area_mm2"]-expected_contacts)<.02,"Axle contact differs from the measured flat bearing strips")
    withdrawal=insertion_witness(base,axle,distances=(0,.2,3,p["axle_af"]+7))
    keepers=[]
    for i,where in enumerate(entries[keeper_name]["metadata"]["assembly_poses"]):
        keeper=pose_shape(solids[keeper_name],where)
        keepers.append({"index":i,"bearing":bearing_with_hull(axle,keeper,8),
                        "withdrawal":insertion_witness(axle,keeper,distances=(0,.2,3,p["axle_af"]+2)),
                        "base_intersection_mm3":float(base.intersect(keeper).Volume())})
        require(keepers[-1]["base_intersection_mm3"]<1e-6,"Retainer collides with a tower or foot")
    gap=p["spool_width"]+2*p["spool_side_clearance"]
    tx=(gap+p["tower_thickness"])/2;seat=p["axis_height"]-p["axle_af"]/2;cheeks=[]
    for x in ([0] if coupon else [-tx,tx]):
        profile=intervals(meshes[base_name],seat+1,1,x)
        require(len(profile)==2,"U-cradle must be open above its bearing floor")
        actual=profile[1][0]-profile[0][1]
        require(abs(actual-(p["axle_af"]+2*p["cradle_clearance"]))<.02,"Cradle aperture does not match final shaft clearance")
        require(min(b-a for a,b in profile)>=6-.02,"U-cradle cheek is below 6 mm")
        cheeks.append({"x_mm":x,"open_width_mm":actual,"side_wall_widths_mm":[b-a for a,b in profile]})
    kprofile=intervals(meshes[keeper_name],p["keeper_thickness"]/2,0,p["axle_af"]/2)
    require(len(kprofile)==2,"Keeper must have one bottom-open slot")
    actual_slot=kprofile[1][0]-kprofile[0][1]
    require(abs(actual_slot-p["notch_width"]-2*p["keeper_side_clearance"])<.02,"Keeper slot width differs from its measured notch fit")
    result={"axle_normal_af_mm":measured_af,"measured_bottom_flat_width_mm":flat_width,
            "axle_bearing":bearing,"axle_withdrawal":withdrawal,"keepers":keepers,
            "cradle_openings":cheeks,"keeper_slot_width_mm":actual_slot}
    if not coupon:
        hub=p["spool_hub_diameter"]/2;radius=p["spool_diameter"]/2;length=p["spool_width"]
        circum=p["axle_af"]/(2*math.cos(math.pi/8));sag=max(0,hub-circum-.1);spool_checks=[]
        for drop in (0,sag):
            origin=cq.Vector(-length/2,0,p["axis_height"]-drop)
            envelope=cq.Solid.makeCylinder(radius,length,origin,cq.Vector(1,0,0)).cut(
                     cq.Solid.makeCylinder(hub,length,origin,cq.Vector(1,0,0)))
            a=float(base.intersect(envelope).Volume());b=float(axle.intersect(envelope).Volume())
            require(a<1e-6 and b<1e-6,"Declared round spool envelope interferes with the stand or axle")
            spool_checks.append({"drop_mm":drop,"base_intersection_mm3":a,"axle_intersection_mm3":b})
        conservative_floor=p["axis_height"]-radius-(hub-p["axle_af"]/2)-p["base_thickness"]
        require(conservative_floor>=3.6-.02,"Conservative hub sag leaves too little floor clearance")
        xy=np.asarray(cross.exterior.coords);u,v=xy[:-1],xy[1:]
        products=u[:,0]*v[:,1]-v[:,0]*u[:,1]
        raw=abs(float(np.sum(products*(u[:,1]**2+u[:,1]*v[:,1]+v[:,1]**2))/12))
        inertia=raw-cross.area*cross.centroid.y**2;require(inertia>0,"Invalid measured axle second moment")
        force=p["assessment_spool_mass_g"]*.00980665;span=2*tx
        stress=force*span/4*(p["axle_af"]/2)/inertia
        deflection=force*span**3/(48*p["assessment_modulus_mpa"]*inertia)
        weight=(p["assessment_printed_mass_g"]+p["assessment_spool_mass_g"])*.00980665
        result.update(spool_envelope={"diameter_mm":2*radius,"width_mm":length,"hub_diameter_mm":2*hub,
                      "collision_samples":spool_checks,"conservative_floor_clearance_mm":conservative_floor},
                      illustrative_loading={"measured_axle_second_moment_mm4":inertia,
                       "assumed_modulus_mpa":p["assessment_modulus_mpa"],"point_load_n":force,"support_span_mm":span,
                       "simple_beam_stress_mpa":stress,"simple_beam_deflection_mm":deflection,
                       "assumed_printed_stand_mass_g":p["assessment_printed_mass_g"],
                       "centred_static_restoring_moment_nmm":weight*p["base_depth"]/2,
                       "assessed_pull_moment_nmm":p["assessment_pull_force_n"]*p["axis_height"],
                       "scope":"Illustrative simply-supported homogeneous beam and centred static load; no material allowable, creep, impact, friction or printed load rating"})
    return result


def _cable_checks(meshes,solids,entries,p):
    base=solids["cable-loom-foot"];where=entries["cable-loom-comb"]["metadata"]["assembly_poses"][0]
    comb=pose_shape(solids["cable-loom-comb"],where);mesh=moved_mesh(meshes["cable-loom-comb"],where)
    bearing=bearing_with_hull(base,comb,100,bottom_area(comb))
    fit=fit_measure(meshes["cable-loom-foot"],mesh,p["base_floor"]+2,p["clearance"])
    frame=sampled_rims(meshes["cable-loom-comb"],5,[.002,*np.arange(.3,p["comb_thickness"],.5),p["comb_thickness"]-.002])
    z=p["base_floor"]+p["comb_height"]-.002;webs=intervals(mesh,z,0,0)
    require(len(webs)==len(p["cable_diameters"])+1,"Cable mouth openings are not the expected independent top-open channels")
    lengths=[b-a for a,b in webs];require(min(lengths)>=5-.02,"Final top cable teeth fall below 5 mm")
    channels=[]
    for i,diameter in enumerate(p["cable_diameters"]):
        actual=webs[i+1][0]-webs[i][1];expected=diameter+2*p["cable_radial_clearance"]
        require(abs(actual-expected)<.03,"Actual top-open cable slot width differs from the configured diameter")
        x=(i-(len(p["cable_diameters"])-1)/2)*p["slot_pitch"]
        bottom=p["base_floor"]+p["comb_height"]-p["slot_depth"]
        probe=cq.Solid.makeCylinder(diameter/2,p["comb_thickness"]+10,
               cq.Vector(x,-p["comb_thickness"]/2-5,bottom+diameter/2+.05),cq.Vector(0,1,0))
        travel=insertion_witness(comb,probe,distances=(0,1,5,p["slot_depth"]+1))
        channels.append({"index":i,"mouth_width_mm":actual,"measured_cable_envelope_mm":diameter,"open_loading_samples":travel})
    withdrawal=insertion_witness(base,comb,distances=(0,.2,3,p["seat_depth"],p["seat_depth"]+2))
    mass=len(channels)*p["assessment_cable_mass_each_g"]
    total_weight=(mass+p["assessment_printed_mass_g"])*.00980665
    restoring=total_weight*p["base_depth"]/2-mass*.00980665*p["assessment_tail_offset_y_mm"]
    pull=p["assessment_pull_force_n"]*(p["comb_height"]+p["base_floor"])
    return {"gravity_seating":bearing,"actual_socket_fit":fit,"withdrawal":withdrawal,
            "frame_face_ligaments":frame,"actual_top_teeth_mm":lengths,"open_cable_channels":channels,
            "illustrative_loading":{"assumed_printed_mass_g":p["assessment_printed_mass_g"],
                "assessed_cable_mass_g":mass,"tail_offset_y_mm":p["assessment_tail_offset_y_mm"],
                "static_restoring_moment_nmm":restoring,"pull_overturning_moment_nmm":pull,
                "scope":"Scenario with assumed printed mass and tail position; no handling, friction, strain-relief or load rating"}}


def folio_exposed_foot_ledges(mesh,ledge_top):
    """Measure both complete exterior bands on their actual top and bed faces.

    Closed socket loops cannot see these features. The main body's outer
    silhouette is measured just above the step; subtraction from the final
    STL's coplanar triangles isolates the exposed bands without using their
    nominal projection. This gate deliberately permits a thin source setting
    to reach measurement so the negative trial tests this independent gate.
    """
    body_outline=unary_union(section(mesh,ledge_top+.002)).convex_hull
    rows=[]
    for z,normal_sign,label in ((ledge_top,1,"ledge_top"),(0,-1,"bed_face")):
        exposed=planar_surface(mesh,z,normal_sign).difference(body_outline)
        bands=list(exposed.geoms) if hasattr(exposed,"geoms") else [exposed]
        bands=[q for q in bands if q.geom_type=="Polygon" and q.area>1e-5]
        require(len(bands)==2,f"Actual exposed folio foot ledge: expected two exterior bands on {label}, found {len(bands)}")
        measurements=[]
        for q in sorted(bands,key=lambda q:q.centroid.x):
            rectangle=q.minimum_rotated_rectangle
            require(abs(rectangle.area-q.area)<.01,
                    "Actual exposed folio foot ledge is no longer a rectangular band; update its measurement scope")
            points=np.asarray(rectangle.exterior.coords)
            lengths=np.linalg.norm(np.diff(points,axis=0),axis=1)
            width=float(lengths.min())
            require(width>=1.3-.025,
                    f"Actual exposed folio foot ledge width={width:.4f} mm on {label}, below 1.3 mm")
            measurements.append({"minimum_planar_width_mm":width,"area_mm2":float(q.area),
                                 "bounds_xy_mm":[float(v) for v in q.bounds]})
        rows.append({"face":label,"z_mm":z,"normal_sign":normal_sign,"bands":measurements})
    return {"required_minimum_width_mm":1.3,"faces":rows,
            "method":"Final STL horizontal triangles minus the measured main-body convex outline immediately above the step; each complete exterior band is measured independently on top and bed",
            "scope":"Both exterior folio foot ledges; socket rims, panel thickness and structural floors have separate checks"}


def _folio_checks(meshes,solids,entries,p):
    base=solids["abrasive-folio-base"];divider=solids["abrasive-folio-divider"]
    floor=p["base_floor"];seat=p["seat_depth"];height=floor+seat
    ledges=folio_exposed_foot_ledges(meshes["abrasive-folio-base"],floor)
    poses=entries["abrasive-folio-divider"]["metadata"]["assembly_poses"];rows=[];placed=[]
    for i,where in enumerate(poses):
        insert=pose_shape(divider,where);placed.append(insert);mm=moved_mesh(meshes["abrasive-folio-divider"],where)
        rows.append({"index":i,"fit":fit_measure(meshes["abrasive-folio-base"],mm,floor+2,p["clearance"]),
                     "bearing":bearing_with_hull(base,insert,100,bottom_area(insert)),
                     "withdrawal":insertion_witness(base,insert,distances=(0,.2,3,seat,seat+2))})
    stack_rows=[];centres=[w["translate_mm"][1]+p["divider_thickness"]/2 for w in poses]
    for i,(a,b) in enumerate(zip(centres,centres[1:])):
        y=(a+b)/2
        stack=cq.Workplane("XY").box(p["sheet_width"],p["stack_thickness"],p["sheet_height"],
                centered=(True,True,False)).val().translate((0,y,height))
        intersections=[float(stack.intersect(s).Volume()) for s in placed]
        require(max(intersections)<1e-6,"Declared abrasive stack crowds a separator or its ribs")
        bearing=bearing_witness(base,stack,p["sheet_width"]*p["stack_thickness"]-.01,
                                p["sheet_width"]*p["stack_thickness"])
        exposed=height+p["sheet_height"]-placed[i].BoundingBox().zmax
        require(abs(exposed-p["exposed_sheet_height"])<.02,"Sheet edge exposure differs from the final leaf height")
        stack_rows.append({"bay":i,"clear_sheet_envelope_mm":[p["sheet_width"],p["stack_thickness"],p["sheet_height"]],
                          "separator_intersection_volumes_mm3":intersections,"floor_bearing":bearing,
                          "exposed_sheet_edge_height_mm":exposed})
    divider_height=seat+p["sheet_height"]-p["exposed_sheet_height"]
    plate=ray_column(meshes["abrasive-folio-divider"],(0,-divider_height/2))
    require(abs(plate["thickness_mm"]-p["divider_thickness"])<.02,"Central sheet support panel thickness mismatch")
    floor_rows=[ray_column(meshes["abrasive-folio-base"],(0,y)) for y in centres]
    require(max(abs(r["thickness_mm"]-floor) for r in floor_rows)<.02,"Separator socket floor differs from actual mesh")
    rim=sampled_rims(meshes["abrasive-folio-base"],3.2,[floor+.002,*np.arange(floor+.25,height,.5),height-.002])
    top=intervals(meshes["abrasive-folio-base"],height-.002,1,0)
    require(min(b-a for a,b in top)>=3.2-.02,"Final exposed socket rims lose material after mouth leads")
    return {"exposed_foot_ledges":ledges,"separator_seats":rows,"sheet_stack_envelopes":stack_rows,"central_panel":plate,
            "socket_floor_columns":floor_rows,"socket_wall_sections":rim,"top_floor_strip_widths_mm":[b-a for a,b in top]}


def validate(variant,p,directory):
    manifest=json.loads((directory/"exports.json").read_text());entries={q["name"]:q for q in manifest["parts"]}
    meshes={name:load_mesh(directory/q["stl"]) for name,q in entries.items()}
    solids={name:cq.importers.importStep(str(directory/q["step"])).val() for name,q in entries.items()}
    if variant=="pour-sort-pan":checks=_pan_checks(meshes["pour-sort-pan"],solids["pour-sort-pan"],p)
    elif variant=="pour-section":
        checks=_pan_checks(meshes["pour-throat-section"],solids["pour-throat-section"],p["pan"],-p["pan"]["spout_end_y"],True)
        checks["derivation"]="Literal final-pan crop, with intentionally exposed inspection faces"
    elif variant=="spool-payout-cradle":checks=_spool_checks(meshes,solids,entries,p)
    elif variant=="axle-fit-coupon":checks=_spool_checks(meshes,solids,entries,p["spool"],True)
    elif variant=="cable-loom-stand":checks=_cable_checks(meshes,solids,entries,p)
    elif variant=="abrasive-sheet-folio":checks=_folio_checks(meshes,solids,entries,p)
    elif variant=="interface-coupons":
        rows=[];base=solids["interface-fit-block"]
        for name in ("folio-fit-blade","comb-fit-blade"):
            for i,where in enumerate(entries[name]["metadata"]["assembly_poses"]):
                s=pose_shape(solids[name],where);m=moved_mesh(meshes[name],where)
                rows.append({"blade":name,"index":i,"fit":fit_measure(meshes["interface-fit-block"],m,p["floor"]+2,p["clearances"][i]),
                             "bearing":bearing_with_hull(base,s,20,bottom_area(s)),
                             "withdrawal":insertion_witness(base,s,distances=(0,.2,3,p["height"]+1))})
        checks={"full_profile_fit_and_seating":rows,
                "socket_rims":sampled_rims(meshes["interface-fit-block"],3.2,[p["floor"]+.002,p["floor"]+2,p["height"]-.002])}
    else:raise ValueError("Unknown family validation variant")
    for name,mesh in meshes.items():
        height=mesh.bounds[1,2];specs=[(2,.002),(2,height*.25),(2,height*.65),(2,height-.002)]
        if name in ("spool-axle","axle-test-bar"):specs=[(0,0),(2,.002),(2,height/2),(2,height-.002)]
        write_sections(directory,name,mesh,specs)
    return {"schema":1,"status":"PASS","family":"bench-service-systems","variant":variant,
            "mesh_sha256":{name:digest(directory/q["stl"]) for name,q in entries.items()},
            "step_sha256":{name:digest(directory/q["step"]) for name,q in entries.items()},
            "checks":checks,"scope":"Final exported geometry and exact posed STEP witnesses; physical printing and actual slicing are separate gates",
            "limitations":["Section/ray probes are finite samples, not a global minimum-normal-thickness proof.",
                           "Virtual spool/cable/sheet envelopes are configured assumptions, not manufacturer measurements.",
                           "Contact/clearance geometry does not qualify material strength, long-term creep, adhesion or printed fit."]}
