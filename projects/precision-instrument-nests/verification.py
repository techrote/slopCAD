"""Independent exported-geometry qualification for Precision Instrument Nests.

Finite measured slices/rays have an explicit scope. Instrument clearance boxes
are parameterized assumptions, not manufacturer's geometry or a physical fit.
"""
from __future__ import annotations
import hashlib
import itertools
import json
from pathlib import Path
import cadquery as cq
import numpy as np
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from fablib import load_mesh, planar_surface, require, section_polygons

def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def intervals(mesh,axis,at):
    origin=np.array(at,dtype=float); origin[axis]=mesh.bounds[0,axis]-10
    direction=np.zeros(3); direction[axis]=1
    hits,_,_=mesh.ray.intersects_location([origin],[direction],multiple_hits=True)
    values=np.sort(hits[:,axis])
    if not len(values): return []
    values=values[np.r_[True,np.diff(values)>1e-5]]
    require(len(values)%2==0,f"Odd ray intersection count: {at}, axis {axis}")
    return [(float(a),float(b)) for a,b in zip(values[::2],values[1::2]) if b-a>1e-6]

def material_probe(mesh,axis,at,label,minimum):
    hits=intervals(mesh,axis,at)
    matches=[(a,b) for a,b in hits if a-1e-5<=at[axis]<=b+1e-5]
    require(len(matches)==1,f"Probe not inside one solid: {label}: {hits}")
    a,b=matches[0]; width=b-a
    require(width>=minimum-.015,f"{label}: {width} below {minimum} mm")
    return {"label":label,"point_mm":at,"axis":"XYZ"[axis],"measured_solid_width_mm":width,"segment_mm":[a,b],"required_minimum_mm":minimum}

def gap_probe(mesh,axis,at,label,expected,tolerance=.025):
    hits=intervals(mesh,axis,at)
    gaps=[(a[1],b[0]) for a,b in zip(hits,hits[1:]) if a[1]-1e-6<=at[axis]<=b[0]+1e-6]
    require(len(gaps)==1,f"Expected one bounded air gap: {label}: {hits}")
    a,b=gaps[0]; width=b-a
    require(abs(width-expected)<tolerance,f"{label}: measured {width}, expected {expected}")
    return {"label":label,"point_mm":at,"axis":"XYZ"[axis],"opening_width_mm":width,"expected_width_mm":expected,"maximum_allowed_error_mm":tolerance,"interval_mm":[a,b]}

def cavity_at(meshes,z,xy):
    filled=unary_union([p for m in meshes for p in section_polygons(m,z)])
    polys=list(filled.geoms) if hasattr(filled,"geoms") else [filled]
    holes=[Polygon(r) for p in polys for r in p.interiors]
    found=[h for h in holes if h.contains(Point(xy))]
    require(len(found)==1,f"No unique cavity at {xy}, z={z}")
    return found[0]

def section_checks(mesh,heights,threshold=1.3):
    rows=[]
    for z in heights:
        if not mesh.bounds[0,2]+1e-6<z<mesh.bounds[1,2]-1e-6: continue
        polygons=section_polygons(mesh,float(z)); rims=[]; webs=[]; hole_count=0
        for poly in polygons:
            holes=[Polygon(h) for h in poly.interiors]; hole_count+=len(holes)
            rims.extend(float(h.distance(poly.exterior)) for h in holes)
            webs.extend(float(a.distance(b)) for a,b in itertools.combinations(holes,2))
        if rims: require(min(rims)>=threshold-.02,f"Closed pocket rim at z={z}: {min(rims)}")
        if webs: require(min(webs)>=threshold-.02,f"Closed pocket web at z={z}: {min(webs)}")
        rows.append({"z_mm":float(z),"solid_components":len(polygons),"closed_pockets":hole_count,
                     "minimum_closed_pocket_to_exterior_mm":min(rims) if rims else None,
                     "minimum_closed_pocket_web_mm":min(webs) if webs else None,
                     "section_area_mm2":float(sum(x.area for x in polygons))})
    return {"method":"Actual STL plane sections; polygon distances within each sampled plane",
            "scope":"Closed cavity rims and webs only. Open scoops, floors, joints and supports have separate probes; no global wall certificate.",
            "threshold_mm":threshold,"section_count":len(rows),"sections":rows}

def overlap(a,b): return sum(x.Volume() for x in a.intersect(b).Solids())

def gravity_contact(part,translation,bodies,label):
    """Require an actual horizontal bearing patch and a stop below the pose."""
    placed=part.translate(tuple(translation))
    require(sum(overlap(placed,b) for b in bodies)<1e-5,f"Seated assembly penetrates: {label}")
    gap=min(placed.distance(b) for b in bodies)
    require(gap<=1e-6,f"Seated assembly is floating: {label}, gap {gap} mm")
    z=placed.BoundingBox().zmin
    def horizontal_faces_at(shape,height):
        result=[]
        for face in shape.Faces():
            bb=face.BoundingBox()
            if abs(bb.zmin-height)<1e-6 and abs(bb.zmax-height)<1e-6:
                result.append(face)
        return result
    feet=horizontal_faces_at(placed,z)
    require(bool(feet),f"No planar foot for gravity seating: {label}")
    foot_area=sum(f.Area() for f in feet)
    floors=[f for body in bodies for f in horizontal_faces_at(body,z)]
    contact_area=sum(sum(f.Area() for f in foot.intersect(floor).Faces()) for foot in feet for floor in floors)
    require(foot_area>1 and contact_area>=foot_area*.999,
            f"Incomplete horizontal bearing contact: {label}, {contact_area}/{foot_area} mm2")
    down=.05
    lowered=placed.translate((0,0,-down))
    stopped_volume=sum(overlap(lowered,b) for b in bodies)
    require(stopped_volume>1e-4,f"No downward seating stop: {label}")
    return {"minimum_gap_mm":float(gap),"planar_foot_area_mm2":float(foot_area),
            "horizontal_bearing_contact_mm2":float(contact_area),"contact_fraction":float(contact_area/foot_area),
            "downward_probe_mm":down,"downward_overlap_mm3":float(stopped_volume),
            "scope":"Exact imported-STEP planar contact and penetration below the seated position; no physical strength rating"}

def extraction(part,translation,bodies,label):
    contact=gravity_contact(part,translation,bodies,label)
    # Negative control: zero interference must not be enough to admit a pose
    # that floats above the floor, even though vertical extraction is possible.
    floating=[translation[0],translation[1],translation[2]+.2]
    try:
        gravity_contact(part,floating,bodies,label+" deliberately lifted")
    except ValueError as exc:
        require("is floating" in str(exc),f"Unexpected negative-contact failure: {exc}")
        rejected=str(exc)
    else:
        raise ValueError(f"Floating assembly incorrectly admitted: {label}")
    rows=[]
    for lift in [0,.2,1,3,8,20,45]:
        placed=part.translate((translation[0],translation[1],translation[2]+lift))
        volume=sum(overlap(placed,b) for b in bodies)
        require(volume<1e-5,f"Interference: {label}, lift {lift}: {volume} mm3")
        rows.append({"lift_mm":lift,"overlap_mm3":volume})
    return {"part":label,"seated_translation_mm":translation,"gravity_contact":contact,
            "deliberate_floating_pose_rejection":rejected,"checks":rows,
            "scope":"Imported STEP bearing contact, downward stop, lifted negative control and seven extraction positions"}

def block(x,y,z):
    return cq.Workplane("XY").box(x[1]-x[0],y[1]-y[0],z[1]-z[0],centered=(False,False,False)).val().translate((x[0],y[0],z[0]))

def support_checks(p,meshes,solids,bodies,pad_name,locations):
    material=[]; openings=[]; paths=[]; clearances=[]
    pad=meshes[pad_name]; foot_z=p["seat_depth"]/2
    material.extend([material_probe(pad,0,[0,0,foot_z],"Locating foot X",p["support_foot_x"]-.02),
                     material_probe(pad,1,[0,0,foot_z],"Locating foot Y",p["support_foot_y"]-.02),
                     material_probe(pad,0,[0,0,float(pad.bounds[1,2])-.1],"Contact crown X",p["support_length"]-.02),
                     material_probe(pad,1,[0,0,float(pad.bounds[1,2])-.1],"Contact crown Y",p["support_width"]-.02)])
    az=p["floor"]-p["seat_depth"]
    for i,(x,y) in enumerate(locations):
        name=next(n for n in bodies if meshes[n].bounds[0,0]<x<meshes[n].bounds[1,0])
        body=meshes[name]; z=p["floor"]-p["seat_depth"]+.6
        wx=gap_probe(body,0,[x,y,z],f"Socket {i+1} X",p["support_foot_x"]+2*p["fit_clearance"])
        wy=gap_probe(body,1,[x,y,z],f"Socket {i+1} Y",p["support_foot_y"]+2*p["fit_clearance"])
        openings.extend([wx,wy])
        material.append(material_probe(body,2,[x,y,.5],f"Socket {i+1} floor",1.8))
        clearances.append({"support":i+1,"xy_mm":[x,y],
            "actual_x_clearance_each_side_mm":(wx["opening_width_mm"]-material[0]["measured_solid_width_mm"])/2,
            "actual_y_clearance_each_side_mm":(wy["opening_width_mm"]-material[1]["measured_solid_width_mm"])/2,
            "assembly_bottom_z_mm":az,"bottom_clearance_mm":0.0,
            "contact_z_mm":az+float(pad.bounds[1,2])})
        paths.append(extraction(solids[pad_name],[x,y,az],[solids[n] for n in bodies],f"{pad_name}-{i+1}"))
    return material,openings,paths,clearances

def caliper_witness(p,solids,body_name,pad_name,locations):
    c=p["floor"]+p["support_rise"]; w=p["clearance_witness"]
    beam=block(w["beam_x"],w["beam_y"],[c,c+w["beam_height"]])
    jaw=block(w["jaw_x"],w["jaw_y"],[c-p["underside_drop"],c+w["jaw_top_above_contact"]])
    slider=block(w["slider_x"],w["slider_y"],[c-p["underside_drop"],c+w["slider_top_above_contact"]])
    witness=beam.fuse(jaw,slider)
    bodies=[solids[body_name]]+[solids[pad_name].translate((x,y,p["floor"]-p["seat_depth"])) for x,y in locations]
    rows=[]
    for lift in [0,1,5,15,30]:
        volumes=[overlap(witness.translate((0,0,lift)),b) for b in bodies]
        require(max(volumes)<1e-5,f"Assumed instrument witness contacts tray/support: {volumes}")
        rows.append({"lift_mm":lift,"maximum_overlap_mm3":max(volumes)})
    return {"status":"PASS_ASSUMED_ENVELOPE_ONLY","manufacturer_geometry":False,"witness_parameters":w,
            "scope":"Parameterized beam and clearance boxes, not a physical fitting or manufacturer model",
            "contact_z_mm":c,"minimum_assumed_underbody_gap_mm":p["support_rise"]-p["underside_drop"],"vertical_access":rows}

def assembled_meshes(manifest,meshes):
    results=[]
    for row in manifest["parts"]:
        meta=row["metadata"]; name=row["name"]
        if "assembly_centres_xy_mm" in meta:
            positions=[[x,y,meta["assembly_z_mm"]] for x,y in meta["assembly_centres_xy_mm"]]
        elif "assembly_translate_mm" in meta: positions=[meta["assembly_translate_mm"]]
        elif name in ["ruler-saddle","beam-saddle","brass-saddle","test-saddle"]: continue
        else: positions=[[0,0,0]]
        for pos in positions:
            m=meshes[name].copy(); m.apply_translation(pos); results.append((name,m))
    return results

def section_svg(directory,variant,p,manifest,meshes):
    """Actual assembled STL section curves, including removable supports."""
    from html import escape
    assembled=assembled_meshes(manifest,meshes)
    xmin=min(m.bounds[0,0] for _,m in assembled); xmax=max(m.bounds[1,0] for _,m in assembled)
    ymin=min(m.bounds[0,1] for _,m in assembled); ymax=max(m.bounds[1,1] for _,m in assembled)
    scale=920/max(xmax-xmin,1); row_height=max(130,(ymax-ymin)*scale+65)
    tests=[("XY: first printable section",2,.12),("XY: above well floor",2,p["floor"]+.2),
           ("XY: below protective rim",2,p["height"]-.1),
           ("XZ: instrument/support line",1,p.get("beam_y",-(p["spine_width"]/2+(p["ruler_width"]+2*p["side_clearance"])/2) if variant=="ruler-bridge-300" else 0))]
    height=int(row_height*3+150+(p["height"]+6)*scale)
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{height}" viewBox="0 0 1040 {height}">',
         '<rect width="100%" height="100%" fill="#f8fafc"/>',
         f'<text x="44" y="28" font-family="sans-serif" font-size="19" fill="#142438">{escape(variant)} — exported STL sections</text>']
    for i,(title,axis,value) in enumerate(tests):
        top=48+i*row_height
        svg.append(f'<text x="44" y="{top+16:.2f}" font-family="sans-serif" font-size="13" fill="#334155">{escape(title)} at {"ZY"[axis==1]} = {value:.3f} mm</text>')
        for name,mesh in assembled:
            normal=[0,0,0]; normal[axis]=1
            origin=[0,0,0]; origin[axis]=value
            path=mesh.section(plane_origin=origin,plane_normal=normal)
            if path is None: continue
            d=[]
            for loop in path.discrete:
                coordinates=loop[:,[0,1] if axis==2 else [0,2]]
                pts=[]
                for x,y in coordinates:
                    px=55+(x-xmin)*scale
                    py=top+40+((ymax-y)*scale if axis==2 else (p["height"]+6-y)*scale)
                    pts.append(f"{px:.3f},{py:.3f}")
                d.append("M"+" L".join(pts)+" Z")
            svg.append(f'<path d="{" ".join(d)}" fill="#6bb7c7" fill-rule="evenodd" stroke="#164e63" stroke-width=".7"/>')
    svg.append(f'<text x="44" y="{height-18}" font-family="sans-serif" font-size="12" fill="#334155">Millimetres; actual CAD mesh sections, not photographs. Physical fit and printing remain untested.</text></svg>')
    (directory/"cross-sections.svg").write_text("\n".join(svg)+"\n")
    return {"file":"cross-sections.svg","sha256":digest(directory/"cross-sections.svg"),"source":"Independent sections of exported STL triangles"}

def static_load_screen(p,manifest,meshes):
    if not p.get("assumed_load_points"): return None
    assembled=assembled_meshes(manifest,meshes)
    density=.0012  # g/mm3: explicit hypothetical solid-plastic assumption
    mass=0.; moment=np.zeros(3); contacts=[]
    for _,m in assembled:
        weight=float(m.volume)*density; mass+=weight; moment+=weight*m.center_mass
        if abs(m.bounds[0,2])<1e-6: contacts.append(planar_surface(m,0,-1))
    for item in p["assumed_load_points"]:
        mass+=item["mass_g"]; moment+=item["mass_g"]*np.array(item["xyz_mm"])
    centre=moment/mass; hull=unary_union(contacts).convex_hull
    require(hull.covers(Point(centre[:2])),"Assumed loaded centre falls outside support hull")
    return {"hypothetical_full_solid_density_g_cm3":1.2,"assumed_tool_loads":p["assumed_load_points"],
            "combined_centre_of_mass_mm":centre.tolist(),"bed_support_margin_mm":float(hull.boundary.distance(Point(centre[:2]))),
            "scope":"Static level-desk screening of explicit point loads and solid plastic. Infill, friction, lifted joins, hand forces, impact and actual tool masses are unqualified."}

def run(variant,p,directory):
    manifest=json.loads((directory/"exports.json").read_text())
    meshes={r["name"]:load_mesh(directory/r["stl"]) for r in manifest["parts"]}
    solids={n:cq.importers.importStep(str(directory/f"{n}.step")).val() for n in meshes}
    material=[]; openings=[]; paths=[]; fit=[]; witnesses=[]
    def add_support(bodies,pad,locations,settings=None):
        rows=support_checks(settings or p,meshes,solids,bodies,pad,locations)
        material.extend(rows[0]); openings.extend(rows[1]); paths.extend(rows[2]); fit.extend(rows[3])
    if variant=="ruler-bridge-300":
        fy=-p["spine_width"]/2-(p["ruler_width"]+2*p["side_clearance"])/2
        ry=p["spine_width"]/2+(p["small_ruler_width"]+2*p["side_clearance"])/2
        xs=[-p["ruler_length"]*p["support_fraction"],p["ruler_length"]*p["support_fraction"]]
        add_support(["left-tray","right-tray"],"ruler-saddle",[[x,fy] for x in xs])
        for name,x in [("left-tray",-120),("right-tray",120)]:
            m=meshes[name]
            material.append(material_probe(m,2,[x,fy,1],"Long-rule full floor",p["floor"]-.02))
            material.append(material_probe(m,1,[x,-p["width"]/2+1,p["height"]-.05],"Front rim away from hand recess",2.4))
            material.append(material_probe(m,1,[x,0,p["height"]-.05],"Central spine away from key",p["spine_width"]-.02))
            openings.append(gap_probe(m,1,[x,fy,p["height"]-2],"Long-rule channel width",p["ruler_width"]+2*p["side_clearance"]))
        for name,x in [("left-tray",-p["ruler_length"]*.2),("right-tray",p["ruler_length"]*.2)]:
            material.append(material_probe(meshes[name],2,[x,-p["width"]/2+2,1],"Floor below open long-rule hand recess",p["floor"]))
        kz=p["height"]-p["key_height"]-p["key_z_clearance"]
        paths.append(extraction(solids["seam-key"],[0,0,kz],[solids["left-tray"],solids["right-tray"]],"seam-key"))
        slot=cavity_at([meshes["left-tray"],meshes["right-tray"]],p["height"]-1,[0,0])
        key=unary_union(section_polygons(meshes["seam-key"],1))
        gap=key.distance(slot.exterior)
        require(slot.contains(key) and gap>=p["fit_clearance"]-.015,"Seam-key profile clearance fails")
        fit.append({"part":"seam-key","actual_minimum_in_plane_clearance_mm":float(gap),"method":"Actual assembled tray and key STL section polygons"})
        contact=p["floor"]+p["support_rise"]
        ruler=block([-p["ruler_length"]/2,p["ruler_length"]/2],[fy-p["ruler_width"]/2,fy+p["ruler_width"]/2],[contact,contact+p["ruler_thickness"]])
        bodies=[solids["left-tray"],solids["right-tray"]]+[solids["ruler-saddle"].translate((x,fy,p["floor"]-p["seat_depth"])) for x in xs]
        ov=max(overlap(ruler,b) for b in bodies); require(ov<1e-5,"Assumed long ruler clashes")
        witnesses.append({"kind":"Assumed rectangular long ruler","dimensions_mm":[p["ruler_length"],p["ruler_width"],p["ruler_thickness"]],"maximum_overlap_mm3":ov})
        length=p["ruler_length"]+2*p["end_clearance"]+2*p["wall"]; rear_start=-length/2+p["wall"]
        rear_centre=rear_start+(p["small_ruler_length"]+2*p["end_clearance"])/2
        material.append(material_probe(meshes["left-tray"],2,[rear_centre,p["width"]/2-2,1],"Floor below open short-rule hand recess",p["floor"]))
        sc=p["floor"]+p["short_ruler_rise"]
        short=block([rear_centre-p["small_ruler_length"]/2,rear_centre+p["small_ruler_length"]/2],
                    [ry-p["small_ruler_width"]/2,ry+p["small_ruler_width"]/2],[sc,sc+p["small_ruler_thickness"]])
        ov=max(overlap(short,b) for b in bodies[:2]); require(ov<1e-5,"Assumed short ruler clashes")
        witnesses.append({"kind":"Assumed short ruler on integral raised rests","maximum_overlap_mm3":ov,"contact_z_mm":sc})
    elif variant=="caliper-sled-150":
        m=meshes["caliper-tray"]; locations=[[x,p["beam_y"]] for x in p["selected_seats_x"]]
        add_support(["caliper-tray"],"beam-saddle",locations)
        length=p["instrument_length"]+2*p["end_clearance"]+2*p["wall"]; width=p["instrument_width"]+2*p["side_clearance"]+2*p["wall"]
        material.append(material_probe(m,2,[-80,-15,1],"Jaw relief floor",p["floor"]-.02))
        material.append(material_probe(m,0,[-length/2+1,0,p["height"]-.05],"Protective end rim",2.4))
        material.append(material_probe(m,1,[-90,-width/2+1,p["height"]-.05],"Side rim outside scoop",2.4))
        for y in (-width/2+2,width/2-2):
            material.append(material_probe(m,2,[p["grasp_x"],y,1],"Floor below open caliper hand recess",p["floor"]))
        openings.append(gap_probe(m,1,[-90,0,p["height"]-2],"Caliper bay width",p["instrument_width"]+2*p["side_clearance"]))
        openings.append(gap_probe(m,0,[0,-15,10],"Caliper bay length",p["instrument_length"]+2*p["end_clearance"]))
        witnesses.append(caliper_witness(p,solids,"caliper-tray","beam-saddle",locations))
    elif variant=="brass-ruler-caddy":
        m=meshes["caddy-body"]; locations=[[x,p["beam_y"]] for x in p["saddle_positions_x"]]
        add_support(["caddy-body"],"brass-saddle",locations)
        material.append(material_probe(m,2,[0,p["ruler_y"],1],"Ruler-well floor away from raised rests",p["floor"]-.02))
        material.append(material_probe(m,1,[55,-p["width"]/2+1,p["height"]-.05],"Caddy front rim",2.4))
        material.append(material_probe(m,1,[0,-20.5,p["height"]-.05],"Ruler/scribe separator",2.4))
        material.append(material_probe(m,2,[0,-p["width"]/2+2,1],"Floor below open caddy ruler hand recess",p["floor"]))
        hand_low=p["floor"]+2
        shoulder=min((p["height"]-hand_low)*.55,44*.22)
        expected_hand_width=44-2*shoulder+2*shoulder*(10-hand_low)/(p["height"]+1-hand_low)
        openings.append(gap_probe(m,0,[0,-p["width"]/2+2,10],"Actual projected hand-opening width at Z10",expected_hand_width))
        openings.append(gap_probe(m,1,[40,p["ruler_y"],10],"Short-rule channel width outside hand opening",p["ruler_width"]+2*p["side_clearance"]))
        openings.append(gap_probe(m,1,[20,p["scribe_y"],10],"Scribe channel width",p["scribe_width"]))
        cx=p["length"]/2-p["wall"]-p["cup_outer_length"]/2-p["cup_fit_clearance"]; cy=p["caliper_y"]
        openings.append(gap_probe(m,0,[cx,cy,p["floor"]+2],"Cup receiver X",p["cup_outer_length"]+2*p["cup_fit_clearance"]))
        openings.append(gap_probe(m,1,[cx,cy,p["floor"]+2],"Cup receiver Y",p["cup_outer_width"]+2*p["cup_fit_clearance"]))
        cup=meshes["parts-cup"]
        material.append(material_probe(cup,2,[0,0,1],"Cup floor",p["cup_floor"]-.02))
        material.append(material_probe(cup,0,[p["cup_outer_length"]/2-1,0,float(cup.bounds[1,2])-.1],"Cup wall",2.4))
        paths.append(extraction(solids["parts-cup"],[cx,cy,p["floor"]],[solids["caddy-body"]],"parts-cup"))
        from shapely.affinity import translate
        socket=cavity_at([m],p["floor"]+2,[cx,cy])
        profile=translate(unary_union(section_polygons(cup,1)),xoff=cx,yoff=cy)
        gap=profile.distance(socket.exterior)
        require(socket.contains(profile) and gap>=p["cup_fit_clearance"]-.015,"Cup clearance fails")
        fit.append({"part":"parts-cup","actual_minimum_in_plane_clearance_mm":float(gap),"grasp_rim_above_tray_mm":float(cup.bounds[1,2]+p["floor"]-p["height"])})
        witnesses.append(caliper_witness(p,solids,"caddy-body","brass-saddle",locations))
        z=p["floor"]+p["ruler_rise"]
        ruler=block([-p["ruler_length"]/2,p["ruler_length"]/2],[p["ruler_y"]-p["ruler_width"]/2,p["ruler_y"]+p["ruler_width"]/2],[z,z+p["ruler_thickness"]])
        ov=overlap(ruler,solids["caddy-body"]); require(ov<1e-5,"Assumed caddy ruler clashes")
        witnesses.append({"kind":"Assumed short ruler on raised rests","contact_z_mm":z,"maximum_overlap_mm3":ov})
    elif variant=="marking-flightdeck":
        m=meshes["marking-deck"]
        material.append(material_probe(m,2,[-14,0,1],"Access-well floor",p["floor"]-.02))
        material.append(material_probe(m,2,[87,44,1],"Protected tip-well floor",p["floor"]-.02))
        material.append(material_probe(m,0,[p["length"]/2-1,0,p["height"]-.05],"Protective tip-end rim",2.4))
        for y in (-p["width"]/2+2,p["width"]/2-2):
            material.append(material_probe(m,2,[p["grasp_x"],y,1],"Floor below open marking-deck hand recess",p["floor"]))
        for x in p["crossbar_positions_x"]:
            for y,d in zip(p["lane_centres_y"],p["groove_diameters"]):
                radius=d/2+p["radial_clearance"]; expected=float(2*np.sqrt(radius**2-1))
                openings.append(gap_probe(m,1,[x,y,p["axis_height"]-1],f"Groove D{d:g} at X{x:g}",expected,.04))
                material.append(material_probe(m,2,[x,y,1],f"Groove D{d:g} to bed",p["floor"]+p["minimum_tip_clearance"]-.4))
        length=p["length"]-2*p["wall"]-2*p["tool_end_clearance"]
        z=p["axis_height"]-p["radial_clearance"]
        for y,d in zip(p["lane_centres_y"],p["groove_diameters"]):
            cylinder=cq.Solid.makeCylinder(d/2,length,cq.Vector(-length/2,y,z),cq.Vector(1,0,0))
            rows=[]
            for lift in [0,1,5,20]:
                ov=overlap(cylinder.translate((0,0,lift)),solids["marking-deck"])
                require(ov<1e-4,f"Shaft D{d} interferes, lift {lift}: {ov}")
                rows.append({"lift_mm":lift,"overlap_mm3":ov})
            witnesses.append({"kind":"Assumed circular shaft settling to bottom of groove","diameter_mm":d,"length_mm":length,
                              "axis_z_mm":z,"bottom_to_tip_floor_mm":z-d/2-p["floor"],"vertical_access":rows})
    elif variant=="fit-coupon":
        length=26*len(p["coupon_clearances"])+10
        for i,c in enumerate(p["coupon_clearances"]):
            add_support(["seat-coupon"],"test-saddle",[[-length/2+18+i*26,0]],{**p,"fit_clearance":c})
    else: raise ValueError(variant)

    sections={}; surfaces={}
    bed_layout=None
    if variant=="caliper-sled-150":
        xy=meshes["caliper-tray"].vertices[:,:2]
        rotation=np.array([[1,-1],[1,1]],dtype=float)/np.sqrt(2)
        rotated=xy@rotation.T
        bed_layout={"part":"caliper-tray","alternative_in_plane_rotation_degrees":45,
                    "actual_rotated_xy_envelope_mm":np.ptp(rotated,axis=0).tolist(),
                    "scope":"Measured from the exported STL; add the actual printer's bed margin, brim and skirt allowance"}
    for name,m in meshes.items():
        h=float(m.bounds[1,2])
        zs=sorted(set([.001,.12,.24,p["floor"]-.001,p["floor"]+.001,h-.801,h-.2,h-.001]+list(np.arange(.6,h,.6))))
        sections[name]=section_checks(m,zs)
        for title,z,sign in [("bed",0,-1),("top",h,1)]:
            surface=planar_surface(m,z,sign)
            surfaces[f"{name}:{title}"]={"z_mm":z,"area_mm2":float(surface.area),"regions":len(surface.geoms) if hasattr(surface,"geoms") else 1}
    return {"status":"PASS","variant":variant,"units":"mm",
            "scope":"Actual exported-STL rays, sections and projected openings; imported STEP assembly/extraction and explicit assumed fit witnesses",
            "mesh_sha256":{name:digest(directory/f"{name}.stl") for name in meshes},
            "material_probes":material,"opening_probes":openings,"assembly_clearances":fit,
            "vertical_insertion_removal_checks":paths,"assumed_instrument_witnesses":witnesses,
            "sections":sections,"exposed_planar_faces":surfaces,"alternative_plate_layout":bed_layout,
            "cross_sections":section_svg(directory,variant,p,manifest,meshes),
            "loaded_stability_screen":static_load_screen(p,manifest,meshes),
            "limitations":["No manufacturer model or measured instrument has been supplied.",
                           "Finite sections and probes are scoped, not an exact global wall-thickness proof.",
                           "Update the explicit clearance_witness and load assumptions when changing the instrument layout.",
                           "Physical fit, wear, strength, material, slicing and effect-plate finish remain separate qualification."]}
