"""Manufacturing measurements from the FINAL exported Industrial Deskware STLs.

This is independent of model.py's nominal construction. Mesh topology, CAD
kernel validity, self-intersections and STEP round trips are the common
pipeline's separate gates. These tests measure sections, closed cavity rims,
axis-normal round bores, floor rays and keyed fits. No global all-surface wall
minimum, successful physical fit, slicer result or load rating is inferred.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import itertools
import json
import math
from pathlib import Path

import numpy as np
import shapely
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import trimesh


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load_mesh(path):
    mesh = trimesh.load_mesh(str(path), process=False)
    require(isinstance(mesh, trimesh.Trimesh), f"Not one mesh: {path}")
    mesh.merge_vertices(digits_vertex=7)
    require(mesh.is_watertight and mesh.is_volume and mesh.is_winding_consistent,
            f"Not a closed positive consistently wound mesh: {path}")
    require(len(mesh.split(only_watertight=False)) == 1, f"Disconnected printable part: {path}")
    return mesh


def section(mesh, z):
    value = mesh.section(plane_normal=[0, 0, 1], plane_origin=[0, 0, z])
    require(value is not None, f"Missing horizontal section at z={z}")
    rings = [Polygon(np.asarray(loop)[:, :2]) for loop in value.discrete if len(loop) >= 4]
    require(rings and all(p.is_valid and p.area > 1e-9 for p in rings),
            f"Invalid final-mesh loops at z={z}")
    rings.sort(key=lambda p: p.area, reverse=True)
    depth = [sum(other.contains(p.representative_point())
                 for other in rings[:i]) for i, p in enumerate(rings)]
    output = []
    for i, outer in enumerate(rings):
        if depth[i] % 2:
            continue
        holes = [p.exterior.coords for j, p in enumerate(rings)
                 if depth[j] == depth[i] + 1 and outer.contains(p.representative_point())]
        result = Polygon(outer.exterior.coords, holes)
        require(result.is_valid, f"Invalid filled section at z={z}")
        output.append(result)
    return output


def flat_top(mesh):
    z = float(mesh.bounds[1, 2])
    mask = ((mesh.face_normals[:, 2] > 0.999999) &
            (np.max(np.abs(mesh.triangles[:, :, 2] - z), axis=1) < 2e-5))
    triangles = [Polygon(t[:, :2]) for t in mesh.triangles[mask]
                 if Polygon(t[:, :2]).area > 1e-10]
    require(triangles, "No exact exposed horizontal top face")
    value = unary_union(triangles)
    require(value.is_valid, "Invalid union of the actual exposed top triangles")
    return [value] if value.geom_type == "Polygon" else list(value.geoms)


def holes_of(polygons):
    return [Polygon(ring) for p in polygons for ring in p.interiors]


def section_metrics(polygons):
    cavities, rims = [], []
    material = unary_union(polygons)
    for p in polygons:
        for ring in p.interiors:
            cavity = Polygon(ring)
            cavities.append(cavity)
            rims.append(float(p.exterior.distance(cavity)))
    webs = []
    separations = []
    for a, b in itertools.combinations(cavities, 2):
        segment = shapely.shortest_line(a, b)
        separation = float(segment.length)
        require(separation > 1e-6, "Closed cavity profiles touch or interfere")
        separations.append(separation)
        # Air between separate tubes is NOT reported as a solid ligament.
        if material.buffer(2e-5).covers(segment):
            webs.append(separation)
    return {
        "section_solid_regions": len(polygons), "closed_cavities": len(cavities),
        "minimum_closed_cavity_to_exterior_mm": min(rims) if rims else None,
        "minimum_inter_pocket_solid_web_mm": min(webs) if webs else None,
        "minimum_void_profile_separation_mm": min(separations) if separations else None,
        "material_area_mm2": float(material.area),
    }


def sweep(mesh, floor, minimum_wall, events=(), expected_holes=None):
    height = float(mesh.bounds[1, 2])
    zs = list(np.arange(floor + 0.02, height - 0.001, 0.5))
    zs += [floor + 0.002, height - 0.002]
    for z in events:
        zs += [z - 0.002, z + 0.002]
    zs = sorted(set(round(float(z), 6) for z in zs if floor < z < height))
    rows = []
    for z in zs:
        metrics = section_metrics(section(mesh, z))
        rim = metrics["minimum_closed_cavity_to_exterior_mm"]
        if rim is not None:
            require(rim >= minimum_wall - 0.025,
                    f"Measured closed cavity wall {rim:.4f} mm below {minimum_wall} mm at z={z}")
        if expected_holes is not None:
            require(metrics["closed_cavities"] == expected_holes(z),
                    f"Unexpected cavity count at z={z}: {metrics['closed_cavities']}")
        rows.append({"z_mm": z, **metrics})
    top = section_metrics(flat_top(mesh))
    if top["minimum_closed_cavity_to_exterior_mm"] is not None:
        require(top["minimum_closed_cavity_to_exterior_mm"] >= minimum_wall - 0.025,
                "Exact top-face rim is below the admitted width")
    measured = [r["minimum_closed_cavity_to_exterior_mm"] for r in rows
                if r["minimum_closed_cavity_to_exterior_mm"] is not None]
    return {
        "measurement": "Final-STL sections every 0.5 mm plus transition-adjacent sections and actual top-face triangles",
        "minimum_required_closed_cavity_wall_mm": minimum_wall,
        "sampled_minimum_closed_cavity_wall_mm": min(measured) if measured else None,
        "section_count": len(rows), "exact_top_face": top, "sections": rows,
        "scope_limit": "Sampled in-plane distances; not a global normal-thickness proof or a slicer qualification",
    }


def floor_ray(mesh, xy, floor):
    locations, _, _ = mesh.ray.intersects_location(
        ray_origins=np.array([[xy[0], xy[1], floor + 0.1]]),
        ray_directions=np.array([[0, 0, -1.0]]), multiple_hits=True)
    heights = sorted(set(round(float(x[2]), 6) for x in locations))
    require(len(heights) == 2 and abs(heights[0]) < 0.001 and abs(heights[1] - floor) < 0.005,
            f"Floor ray at {xy} does not enclose the specified floor: {heights}")
    return {"xy_mm": [float(v) for v in xy], "measured_floor_mm": heights[1] - heights[0]}


def column_height(mesh, xy):
    locations, _, _ = mesh.ray.intersects_location(
        ray_origins=np.array([[xy[0], xy[1], float(mesh.bounds[1, 2]) + 1]]),
        ray_directions=np.array([[0, 0, -1.0]]), multiple_hits=True)
    require(len(locations) >= 2, "Missing retaining-wall column")
    return float(np.max(locations[:, 2]) - np.min(locations[:, 2]))


def strips(mesh, z, axis, fixed):
    material = unary_union(section(mesh, z))
    bounds = mesh.bounds
    if axis == "x":
        line = LineString([(bounds[0, 0]-2, fixed), (bounds[1, 0]+2, fixed)])
    else:
        line = LineString([(fixed, bounds[0, 1]-2), (fixed, bounds[1, 1]+2)])
    result = material.intersection(line)
    segments = list(result.geoms) if hasattr(result, "geoms") else [result]
    lengths = sorted(float(seg.length) for seg in segments
                     if seg.geom_type == "LineString" and seg.length > 1e-4)
    require(lengths, "No measured material strips")
    return {"z_mm": z, "axis": axis, "fixed_coordinate_mm": fixed, "solid_strip_lengths_mm": lengths}


def nearest_hole(mesh, z, expected_xy):
    holes = holes_of(section(mesh, z))
    require(holes, f"No closed pocket near {expected_xy} at z={z}")
    expected = Point(*expected_xy)
    hole = min(holes, key=lambda p: p.centroid.distance(expected))
    require(hole.centroid.distance(expected) < 0.04, "Measured bore axis departed from the configured axis")
    return hole


def round_bore(mesh, origin, axis, diameter, test_distance):
    origin = np.asarray(origin, dtype=float)
    axis = np.asarray(axis, dtype=float)
    axis /= np.linalg.norm(axis)
    radial = np.array([axis[2], 0, -axis[0]]) if abs(axis[1]) < 1e-9 else np.cross([0, 0, 1], axis)
    radial /= np.linalg.norm(radial)
    tangent = np.cross(axis, radial)
    point = origin + test_distance * axis
    path = mesh.section(plane_normal=axis, plane_origin=point)
    require(path is not None, "No axis-normal bore section")
    polygons = []
    for loop in path.discrete:
        local = np.asarray(loop) - point
        poly = Polygon(np.column_stack([local @ radial, local @ tangent]))
        if poly.is_valid and poly.area > 1e-6 and poly.contains(Point(0, 0)):
            polygons.append(poly)
    require(polygons, "Axis-normal bore profile is not closed around its axis")
    cavity = min(polygons, key=lambda poly: poly.area)
    xy = np.asarray(cavity.exterior.coords)
    angles = np.linspace(0, math.pi, 72, endpoint=False)
    normals = np.column_stack([np.cos(angles), np.sin(angles)])
    widths = np.ptp(xy @ normals.T, axis=0)
    require(float(np.min(widths)) >= diameter - 0.04 and float(np.max(widths)) <= diameter + 0.04,
            f"Normal-axis diameter mismatch: {widths.min()}..{widths.max()} vs {diameter}")
    return {
        "configured_diameter_mm": diameter, "minimum_measured_normal_width_mm": float(widths.min()),
        "maximum_measured_normal_width_mm": float(widths.max()),
        "plane_origin_mm": point.tolist(), "plane_normal": axis.tolist(),
        "profile_area_mm2": float(cavity.area),
    }


def _svg(polygons, x, y, width, height):
    shape = unary_union(polygons)
    xmin, ymin, xmax, ymax = shape.bounds
    scale = min((width-36)/(xmax-xmin), (height-54)/(ymax-ymin))
    ox, oy = x+width/2-scale*(xmin+xmax)/2, y+height/2+scale*(ymin+ymax)/2+10
    paths = []
    for poly in polygons:
        rings = [poly.exterior, *poly.interiors]
        commands = []
        for ring in rings:
            points = np.asarray(ring.coords)
            commands.append("M " + " L ".join(f"{ox+scale*a:.3f},{oy-scale*b:.3f}" for a,b in points) + " Z")
        paths.append(f'<path d="{" ".join(commands)}" fill="#548096" stroke="#173847" stroke-width="0.8" fill-rule="evenodd"/>')
    return "".join(paths)


def write_sections(directory, name, mesh, heights):
    panels = []
    for i, z in enumerate(heights[:4]):
        x, y = (i % 2)*600, 80+(i//2)*360
        panels.append(f'<text x="{x+20}" y="{y+25}" font-size="18">Horizontal final-STL section, Z={z:.3f} mm</text>')
        panels.append(_svg(section(mesh, z), x, y+20, 600, 330))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="830" viewBox="0 0 1200 830">'
           '<rect width="1200" height="830" fill="#f7f8f7"/>'
           '<g font-family="sans-serif" fill="#173847">'
           f'<text x="24" y="35" font-size="25">{html.escape(name)} — measured CAD sections</text>'
           '<text x="24" y="62" font-size="15">Actual exported mesh; independent panel scales; not a photograph or printed-fit result.</text>'
           + "".join(panels) + '</g></svg>')
    (directory / (name + "-sections.svg")).write_text(svg)


def _gravity_contact(receiver, seated, floor):
    """Require actual planar floor contact, not merely zero interference."""
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    distance = BRepExtrema_DistShapeShape(receiver.wrapped, seated.wrapped)
    distance.Perform()
    require(distance.IsDone(), "STEP seating-distance calculation failed")
    gap = float(distance.Value())
    require(gap < 1e-6, f"Cartridge floats above the receiver: gap {gap} mm")

    def planar_faces(shape, sign):
        result = []
        for face in shape.Faces():
            bb = face.BoundingBox()
            if (face.geomType() == "PLANE" and abs(bb.zmin-floor) < 2e-5
                    and abs(bb.zmax-floor) < 2e-5 and face.normalAt().z*sign > 0.999999):
                result.append(face)
        return result

    floors, bottoms = planar_faces(receiver, 1), planar_faces(seated, -1)
    require(floors and bottoms, "Declared seating height has no opposing planar floor/base faces")
    base_area = sum(face.Area() for face in bottoms)
    patches = []
    contact_area = 0.0
    for bottom in bottoms:
        for support in floors:
            common = bottom.intersect(support)
            area = float(common.Area())
            if area > 1e-7:
                contact_area += area
                patches.append(common)
    require(base_area > 1 and contact_area > 1, "Seating requires positive-area floor contact")
    fraction = contact_area/base_area
    require(0.999999 <= fraction <= 1.000001,
            f"Cartridge floor does not support its complete base: fraction {fraction}")
    triangles = []
    for patch in patches:
        vertices, faces = patch.tessellate(0.01, 0.08)
        xy = np.asarray([[v.x, v.y] for v in vertices])
        triangles.extend(Polygon(xy[list(face)]) for face in faces)
    footprint = unary_union(triangles)
    centre = seated.Center()
    projected = Point(centre.x, centre.y)
    require(footprint.is_valid and footprint.contains(projected),
            "Unloaded cartridge centre of mass is outside its actual contact footprint")
    margin = float(footprint.boundary.distance(projected))
    require(margin > 1e-3, "Unloaded cartridge balances on a contact edge")
    return {"minimum_surface_distance_mm": gap, "contact_floor_z_mm": floor,
            "exact_planar_contact_area_mm2": contact_area,
            "module_planar_base_area_mm2": float(base_area),
            "supported_base_fraction": float(fraction),
            "unloaded_solid_centre_of_mass_xy_mm": [float(centre.x), float(centre.y)],
            "centre_of_mass_inside_contact_footprint": True,
            "centre_of_mass_contact_margin_mm": margin,
            "method": "OpenCascade STEP distance and exact planar-face intersections; projected contact footprint from those faces",
            "scope": "Rigid nominal geometry and homogeneous unloaded module; printed fit, infill and loaded handling remain provisional"}


def _step_fit(directory, p):
    """Exact STEP interference, gravity seating and withdrawal witnesses."""
    import cadquery as cq
    receiver = cq.importers.importStep(str(directory / "cartridge-receiver.step")).val()
    rows = []
    for name, x in [("cartridge-tri-bay", -p["pitch"]/2), ("cartridge-long-parts", p["pitch"]/2)]:
        insert = cq.importers.importStep(str(directory / (name + ".step"))).val()
        samples = []
        for lift in (0, 1, 3, 6, 8):
            positioned = insert.translate((x, 0, p["receiver_floor"] + lift))
            interference = receiver.intersect(positioned).Volume()
            require(interference < 1e-5, f"STEP cartridge interferes during removal: {name}, lift {lift}")
            samples.append({"lift_mm": lift, "intersection_volume_mm3": float(interference)})
        gravity = _gravity_contact(receiver, insert.translate((x, 0, p["receiver_floor"])), p["receiver_floor"])
        rows.append({"part": name, "samples": samples, "gravity_seating": gravity})
    return {"method": "OpenCascade STEP intersections; actual gravity-floor contact; seated and four lift positions",
            "scope": "Sampled withdrawal positions; constant/widening socket walls make intermediate vertical motion monotonic",
            "results": rows}


def validate(variant, p, directory):
    directory = Path(directory)
    manifest = json.loads((directory / "exports.json").read_text())
    meshes = {part["name"]: load_mesh(directory / part["stl"]) for part in manifest["parts"]}
    result = {
        "schema": 1, "status": "PASS", "family": "industrial-deskware", "variant": variant,
        "scope": "Exported-mesh manufacturing geometry; physical fit/strength and actual slicer gates remain separate",
        "mesh_sha256": {name: hashlib.sha256((directory/(name+".stl")).read_bytes()).hexdigest() for name in meshes},
        "checks": {}, "limitations": [
            "Section/ray samples do not establish the exact global minimum normal wall thickness.",
            "Empty homogeneous-solid stability is screened by the common validator; loaded stability remains provisional.",
            "No generated image is physical-print evidence; previews derive only from actual delivered mesh geometry.",
        ],
    }
    checks = result["checks"]
    if variant in ("reactor-cup", "reactor-cup-clean"):
        name, mesh = next(iter(meshes.items()))
        checks["wall_sections"] = sweep(mesh, p["floor"], 2.4,
            events=(p["foot_shoulder_z"], p["belt_z"], p["height"]-p["mouth_lead"]),
            expected_holes=lambda z: 1)
        checks["floor_rays"] = [floor_ray(mesh, xy, p["floor"]) for xy in [(0, 0), (12, 0), (0, 12)]]
        cavity = holes_of(flat_top(mesh))[0]
        vertices = np.asarray(cavity.exterior.coords)
        angles = np.radians([0, 60, 120])
        widths = np.ptp(vertices @ np.column_stack([np.cos(angles), np.sin(angles)]).T, axis=0)
        expected = p["body_top_af"] - 2*p["wall"] + 2*p["mouth_lead"]
        require(float(np.max(abs(widths-expected))) < 0.01, "Cup top opening AF differs from the actual profile")
        throat = []
        for z in (p["floor"]+0.01, p["height"]/2, p["height"]-p["mouth_lead"]-0.002):
            ring = np.asarray(holes_of(section(mesh,z))[0].exterior.coords)
            throat.append(float(np.min(np.ptp(ring @ np.column_stack([np.cos(angles),np.sin(angles)]).T,axis=0))))
        checks["actual_opening"] = {"top_af_mm": widths.tolist(), "sampled_throat_af_mm": min(throat),
                                   "maximum_suggested_straight_tool_envelope_mm": min(throat)-2.0}
        write_sections(directory, name, mesh, [0.002, p["floor"]+0.02, p["height"]/2, p["height"]-0.002])
    elif variant == "outrigger-tool-dock":
        mesh = meshes["outrigger-tool-dock"]
        checks["wall_sections"] = sweep(mesh,p["floor"],2.8,
            events=(p["central_height"],p["height"]-p["mouth_height"]),
            expected_holes=lambda z: 7 if z < p["central_height"] else 6)
        bores, floors = [], []
        for i, (diameter, angle) in enumerate(zip(p["bore_diameters"],p["tilts"])):
            phi, theta = math.radians(i*60), math.radians(angle)
            radial = np.array([math.cos(phi),math.sin(phi)])
            origin = np.r_[p["axis_radius"]*radial,p["floor"]]
            axis = np.r_[math.sin(theta)*radial,math.cos(theta)]
            normal = round_bore(mesh,origin,axis,diameter,(p["height"]-p["floor"])*0.45/math.cos(theta))
            zs = [p["floor"]+4,p["height"]-4]
            holes = [nearest_hole(mesh,z,(p["axis_radius"]+(z-p["floor"])*math.tan(theta))*radial) for z in zs]
            centroids = [np.array(hole.centroid.coords[0]) for hole in holes]
            measured = math.degrees(math.atan2(float(np.linalg.norm(centroids[1]-centroids[0])),zs[1]-zs[0]))
            require(abs(measured-angle)<0.04,"Actual bore tilt differs from its declared angle")
            normal.update({"station":i+1,"measured_tilt_degrees":measured,
                           "horizontal_shaft_profile_area_mm2":[float(hole.area) for hole in holes]})
            bores.append(normal)
            floors.append(floor_ray(mesh,origin[:2],p["floor"]))
        checks["round_bores"] = bores
        checks["floor_rays"] = floors + [floor_ray(mesh,(0,0),p["floor"])]
        require(checks["wall_sections"]["exact_top_face"]["closed_cavities"]==6,
                "Final projected tube openings do not remain six independent pockets")
        near_floor = holes_of(section(mesh,p["floor"]+0.02))
        central = min(near_floor,key=lambda h:h.centroid.distance(Point(0,0)))
        distances = [float(central.distance(h)) for h in near_floor if h is not central]
        require(len(distances)==6 and min(distances)>=3.6-0.02,"Bores interfere with the central well")
        checks["independent_central_well"] = {"measured_floor_level_pocket_to_well_mm":distances}
        write_sections(directory,"outrigger-tool-dock",mesh,[0.002,p["floor"]+0.02,32.0,p["height"]-0.002])
    elif variant == "service-tray":
        mesh = meshes["service-tray"]
        checks["wall_sections"] = sweep(mesh,p["floor"],4.0,
            events=(p["floor"]+p["scoop_rise"],p["finger_centre_z"]-p["finger_radius"]))
        rays = [(i*p["front_pitch"],p["front_y"]) for i in (-1,0,1)] + [(0,p["rear_y"])]
        checks["floor_rays"] = [floor_ray(mesh,xy,p["floor"]) for xy in rays]
        rows = [strips(mesh,p["height"]-0.002,"x",y) for y in (p["front_y"],p["rear_y"])]
        rows += [strips(mesh,p["height"]-0.002,"y",0)]
        require(min(min(row["solid_strip_lengths_mm"]) for row in rows)>=5.0-0.02,
                "Tray divider or rim is too narrow after all finger/scallop cuts")
        checks["actual_top_rim_and_dividers"] = rows
        retained = [column_height(mesh,(i*p["front_pitch"],-p["depth"]/2+5)) for i in (-1,0,1)]
        require(min(retained)>=p["floor"]+10-0.02,"Finger scallop leaves too little retaining wall")
        checks["finger_access"] = {"retained_wall_height_mm":retained,
            "note":"Front scallops are intentional open edges; their clear openings are not falsely counted as missing walls."}
        write_sections(directory,"service-tray",mesh,[0.002,p["floor"]+0.02,14.0,p["height"]-0.002])
    elif variant == "cartridge-station":
        receiver = meshes["cartridge-receiver"]
        checks["receiver_sections"] = sweep(receiver,p["receiver_floor"],3.6,
                                           events=(6.0,p["receiver_height"]-0.8))
        row = strips(receiver,p["receiver_height"]-0.002,"x",0)
        require(min(row["solid_strip_lengths_mm"])>=3.6-0.02,"Complete receiver mouth cuts weaken the middle wall")
        checks["receiver_mouth_strips"] = row
        checks["receiver_floors"] = [floor_ray(receiver,(x,0),p["receiver_floor"])
                                   for x in (-p["pitch"]/2,p["pitch"]/2)]
        receptacles = holes_of(section(receiver,p["receiver_floor"]+0.4))
        require(len(receptacles)==2,"Closed receiver fit section must contain two complete sockets")
        fit_rows = []
        for name,x in [("cartridge-tri-bay",-p["pitch"]/2),("cartridge-long-parts",p["pitch"]/2)]:
            mesh = meshes[name]
            checks[name] = sweep(mesh,p["cartridge_floor"],2.4,
                                  events=(6.0,p["label_bottom"],p["label_bottom"]+p["label_flat_height"],
                                          p["label_bottom"]+p["label_flat_height"]+p["label_roof_rise"],
                                          p["cartridge_height"]-p["lip_projection"]-1.8),
                                  expected_holes=lambda z:3)
            checks[name]["floor_ray"] = floor_ray(mesh,(0,0),p["cartridge_floor"])
            outer = max(section(mesh,2),key=lambda q:q.area)
            moved = translate(Polygon(outer.exterior),xoff=x)
            hole = min(receptacles,key=lambda q:abs(q.centroid.x-x))
            require(hole.contains(moved),"Cartridge does not fit the actual mesh socket outline")
            gap = float(hole.exterior.distance(moved.exterior))
            require(abs(gap-p["clearance_per_side"])<0.015,"Complete keyed-corner clearance differs from configured clearance")
            fit_rows.append({"part":name,"measured_minimum_xy_clearance_mm_per_side":gap})
            write_sections(directory,name,mesh,[0.002,p["cartridge_floor"]+0.02,20.0,p["cartridge_height"]-0.002])
        checks["keyed_fit"] = fit_rows
        checks["step_assembly_and_withdrawal"] = _step_fit(directory,p)
        checks["assembled_envelope_mm"] = [p["receiver_width"],p["receiver_depth"],p["receiver_floor"]+p["cartridge_height"]]
        write_sections(directory,"cartridge-receiver",receiver,[0.002,p["receiver_floor"]+0.02,8.0,p["receiver_height"]-0.002])
    elif variant == "fit-coupons":
        sockets,plug = meshes["keyed-fit-sockets"],meshes["keyed-fit-plug"]
        checks["socket_sections"] = sweep(sockets,p["floor"],3.6,expected_holes=lambda z:3)
        holes = holes_of(section(sockets,p["floor"]+0.1))
        outer = max(section(plug,2),key=lambda q:q.area)
        rows = []
        for x,c in zip((-p["pitch"],0,p["pitch"]),p["clearances"]):
            moved = translate(Polygon(outer.exterior),xoff=x)
            hole = min(holes,key=lambda q:abs(q.centroid.x-x))
            require(hole.contains(moved),"Gauge plug does not fit")
            gap = float(hole.exterior.distance(moved.exterior))
            require(abs(gap-c)<0.015,"Gauge clearance differs from the actual keyed profiles")
            rows.append({"socket_x_mm":x,"clearance_mm_per_side":gap,"nominal_mm_per_side":c})
        checks["actual_clearances"] = rows
        checks["floors"] = [floor_ray(sockets,(x,0),p["floor"]) for x in (-p["pitch"],0,p["pitch"])]
        write_sections(directory,"keyed-fit-sockets",sockets,[0.002,p["floor"]+0.02,8.0,p["height"]-0.002])
        write_sections(directory,"keyed-fit-plug",plug,[0.002,2.0,p["plug_height"]-0.002,p["plug_height"]+5])
    elif variant == "bore-coupon":
        mesh = meshes["inclined-bore-coupon"]
        checks["wall_sections"] = sweep(mesh,p["floor"],3.6,expected_holes=lambda z:3)
        theta = math.radians(p["tilt"])
        axis = np.array([math.sin(theta),0,math.cos(theta)])
        checks["bores"],checks["floors"] = [],[]
        for y,diameter in zip((-p["pitch"],0,p["pitch"]),p["bore_diameters"]):
            origin = np.array([p["floor_axis_x"],y,p["floor"]])
            checks["bores"].append(round_bore(mesh,origin,axis,diameter,15))
            checks["floors"].append(floor_ray(mesh,origin[:2],p["floor"]))
        write_sections(directory,"inclined-bore-coupon",mesh,[0.002,p["floor"]+0.02,20.0,p["height"]-0.002])
    else:
        mesh = meshes["dock-critical-section"]
        floor,height = p["dock"]["floor"],p["dock"]["height"]
        checks["closed_barrel_sections"] = sweep(mesh,floor,2.8,
                                               events=(p["dock"]["central_height"],height-1.2))
        require(checks["closed_barrel_sections"]["exact_top_face"]["closed_cavities"]==1,
                "Critical-section coupon must retain one complete projected bore mouth")
        checks["floor"] = floor_ray(mesh,(p["dock"]["axis_radius"]-p["crop_x_min"],0),floor)
        checks["derivation"] = "Literal Boolean crop of the complete dock; cut surfaces are inspection faces, not a storage-product exterior."
        write_sections(directory,"dock-critical-section",mesh,[0.002,floor+0.02,32.0,height-0.002])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant")
    parser.add_argument("--directory",type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    directory = args.directory or here/args.variant
    params = json.loads((here/args.variant/"params.json").read_text())
    result = validate(args.variant,params,directory)
    (directory/"family-validation.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"status":result["status"],"variant":args.variant,"checks":list(result["checks"])}))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
