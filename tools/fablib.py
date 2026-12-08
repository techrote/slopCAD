"""Exact CAD export and independent exported-mesh qualification.

STL vertex welding only restores triangle-soup topology. No faces are removed,
filled or repaired. Minimum walls and tool access require the family checks.
"""
from __future__ import annotations
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import re
import cadquery as cq
import numpy as np
from OCP.BRepAlgoAPI import BRepAlgoAPI_Check
import pymeshlab
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
import trimesh

LINEAR_DEFLECTION_MM = 0.01
ANGULAR_DEFLECTION_RAD = 0.08

def require(condition, message):
    if not condition:
        raise ValueError(message)

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+"\n")

def versions():
    return {n:version(n) for n in ("cadquery","cadquery-ocp","numpy","trimesh","shapely","pymeshlab")}

def as_shape(value):
    if isinstance(value,cq.Workplane):
        vals=value.vals()
        require(len(vals)==1,"A printable part needs one top-level shape")
        value=vals[0]
    require(isinstance(value,cq.Shape),"Expected CadQuery Shape/Workplane")
    return value

def solid_metrics(shape):
    shape=as_shape(shape)
    require(shape.isValid(),"OpenCascade BRepCheck rejected solid")
    require(len(shape.Solids())==1,"Each printable part must contain one solid")
    require(shape.Volume()>1e-8,"Nonpositive CAD volume")
    check=BRepAlgoAPI_Check(shape.wrapped,True,True)
    require(check.IsValid(),"OpenCascade Boolean/self-interference check failed")
    bb=shape.BoundingBox()
    return {"brep_valid":True,"boolean_self_interference_check":True,
            "solids":1,"volume_mm3":float(shape.Volume()),
            "bounds_mm":[[bb.xmin,bb.ymin,bb.zmin],[bb.xmax,bb.ymax,bb.zmax]],
            "extents_mm":[bb.xlen,bb.ylen,bb.zlen],
            "faces":len(shape.Faces()),"edges":len(shape.Edges())}

def export_part(directory,part,source_paths=()):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    name=part["name"]
    require(bool(re.fullmatch(r"[a-z0-9][a-z0-9_-]*",name)),f"Unsafe part name {name}")
    shape=as_shape(part["shape"]);cad=solid_metrics(shape)
    require(abs(cad["bounds_mm"][0][2])<1e-5,f"{name} is not on Z=0")
    stl,step=directory/f"{name}.stl",directory/f"{name}.step"
    require(shape.exportStl(str(stl),tolerance=LINEAR_DEFLECTION_MM,
        angularTolerance=ANGULAR_DEFLECTION_RAD,ascii=False,relative=False,parallel=False),
        f"STL export failed: {name}")
    cq.exporters.export(shape,str(step),exportType="STEP",opt={"write_pcurves":False})
    require(step.is_file() and step.stat().st_size>100,f"STEP export failed: {name}")
    return {"name":name,"stl":stl.name,"step":step.name,
        "stl_sha256":sha256(stl),"step_sha256":sha256(step),"cad":cad,
        "metadata":part.get("metadata",{}),"features":part.get("features",[])}

def export_parts(directory,parts,source_paths=(),family="",variant="",params=None):
    names=[p["name"] for p in parts]
    require(bool(parts) and len(names)==len(set(names)),"Missing or duplicate parts")
    rows=[export_part(directory,p) for p in parts]
    root=Path(__file__).resolve().parents[1]
    def source_name(p):
        try: return str(Path(p).resolve().relative_to(root))
        except ValueError: return Path(p).name
    result={"schema":1,"family":family,"variant":variant,"units":"mm",
        "status":"EXPORTED_PENDING_INDEPENDENT_VALIDATION",
        "disposition":"Experimental / Draft / HOLD; unprinted",
        "coordinates":"right handed; X width, +Y rear, +Z print-up; bed Z=0",
        "export_settings":{"absolute_linear_deflection_mm":LINEAR_DEFLECTION_MM,
            "angular_deflection_rad":ANGULAR_DEFLECTION_RAD,"relative_deflection":False,"binary_stl":True},
        "versions":versions(),"parameters":params or {},
        "sources_sha256":{source_name(p):sha256(p) for p in source_paths},"parts":rows}
    write_json(Path(directory)/"exports.json",result)
    return result

def load_mesh(path):
    mesh=trimesh.load_mesh(str(path),process=False)
    require(isinstance(mesh,trimesh.Trimesh),f"Not triangle mesh: {path}")
    require(np.isfinite(mesh.vertices).all(),f"Nonfinite coordinates: {path}")
    mesh.merge_vertices(digits_vertex=7)
    return mesh

def planar_surface(mesh,z,normal_sign=1):
    mask=((np.abs(mesh.face_normals[:,2]-normal_sign)<1e-6)&
          (np.max(np.abs(mesh.triangles[:,:,2]-z),axis=1)<2e-5))
    faces=[Polygon(t[:,:2]) for t in mesh.triangles[mask] if Polygon(t[:,:2]).area>1e-10]
    require(bool(faces),f"No planar face at z={z}")
    return unary_union(faces)

def section_polygons(mesh,z):
    path=mesh.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    require(path is not None,f"No section at z={z}")
    rings=[Polygon(p[:,:2]) for p in path.discrete if len(p)>=4]
    require(bool(rings) and all(p.is_valid and p.area>1e-10 for p in rings),f"Invalid rings z={z}")
    parents=[]
    for i,ring in enumerate(rings):
        containers=[j for j,other in enumerate(rings) if j!=i and other.area>ring.area
                    and other.contains(ring.representative_point())]
        parents.append(min(containers,key=lambda j:rings[j].area) if containers else None)
    def depth(i):
        d=0;seen=set()
        while parents[i] is not None:
            require(i not in seen,"Cyclic section nesting")
            seen.add(i);i=parents[i];d+=1
        return d
    result=[]
    for i,ring in enumerate(rings):
        if depth(i)%2==0:
            holes=[other.exterior.coords for j,other in enumerate(rings) if parents[j]==i]
            result.append(Polygon(ring.exterior.coords,holes))
    require(all(p.is_valid for p in result),f"Invalid filled section z={z}")
    return result

def validate_mesh(path,expected_cad=None):
    path=Path(path);mesh=load_mesh(path)
    require(len(mesh.faces)>3,"Too few triangles")
    degenerate=int(np.count_nonzero(mesh.area_faces<=1e-10))
    sorted_faces=np.sort(mesh.faces,axis=1)
    duplicate=len(sorted_faces)-len(np.unique(sorted_faces,axis=0))
    require(degenerate==0 and duplicate==0,
            f"{path.name}: {degenerate} degenerate, {duplicate} duplicate faces")
    require(mesh.is_watertight,f"Not watertight: {path.name}")
    require(mesh.is_winding_consistent,f"Inconsistent winding: {path.name}")
    require(mesh.is_volume and mesh.volume>0,f"No positive volume: {path.name}")
    components=len(mesh.split(only_watertight=False))
    require(components==1,f"Disconnected components: {path.name}: {components}")
    require(np.all(np.bincount(mesh.edges_unique_inverse)==2),f"Nonmanifold edges: {path.name}")
    ms=pymeshlab.MeshSet()
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=np.asarray(mesh.vertices,dtype=np.float64),
                              face_matrix=np.asarray(mesh.faces,dtype=np.int32)))
    ms.apply_filter("compute_selection_by_self_intersections_per_face")
    intersections=int(ms.current_mesh().selected_face_number())
    require(intersections==0,f"{path.name}: {intersections} self-intersecting triangles")
    require(abs(mesh.bounds[0,2])<2e-5,f"Mesh not on bed: {path.name}")
    bed=planar_surface(mesh,0,-1)
    require(bed.is_valid and bed.area>1e-4,f"Invalid flat contact: {path.name}")
    support=bed.convex_hull;com=Point(mesh.center_mass[:2])
    require(support.covers(com),f"Empty homogeneous COM outside support: {path.name}")
    downward=mesh.face_normals[:,2]<-1e-5
    nonbed=np.max(mesh.triangles[:,:,2],axis=1)>.03
    angles=np.degrees(np.arcsin(np.clip(-mesh.face_normals[:,2],0,1)))
    result={"status":"PASS","mesh_sha256":sha256(path),"triangles":len(mesh.faces),
        "vertices_after_welding":len(mesh.vertices),"watertight":True,"winding_consistent":True,
        "positive_volume":True,"connected_components":components,
        "euler_characteristic":int(mesh.euler_number),"nonmanifold_edges":0,
        "degenerate_faces":degenerate,"duplicate_faces":duplicate,
        "self_intersecting_triangles_meshlab":intersections,"bounds_mm":mesh.bounds.tolist(),
        "extents_mm":mesh.extents.tolist(),"volume_mm3":float(mesh.volume),
        "surface_area_mm2":float(mesh.area),"bed_contact_area_mm2":float(bed.area),
        "bed_contact_components":len(bed.geoms) if hasattr(bed,"geoms") else 1,
        "empty_uniform_solid_centre_of_mass_mm":mesh.center_mass.tolist(),
        "empty_uniform_solid_stability_margin_mm":float(support.boundary.distance(com)),
        "overhang_screen":{"angle_convention":"degrees from vertical; horizontal underside is 90",
            "nonbed_downward_area_over_45deg_mm2":float(mesh.area_faces[downward&nonbed&(angles>45.1)].sum()),
            "nonbed_downward_area_over_60deg_mm2":float(mesh.area_faces[downward&nonbed&(angles>60.1)].sum()),
            "maximum_downward_angle_deg":float(angles[downward&nonbed].max(initial=0)),
            "scope":"Normal-angle screen only; bridging and toolpaths require separate review"},
        "wall_thickness_scope":"Family-specific measurements; no global all-surface minimum claimed",
        "stability_scope":"Empty homogeneous solid, not unknown infill or loaded tools"}
    if expected_cad is not None:
        ve=abs(mesh.volume-expected_cad["volume_mm3"])/expected_cad["volume_mm3"]
        be=float(np.max(np.abs(mesh.bounds-np.array(expected_cad["bounds_mm"]))))
        require(ve<.002,f"Mesh/CAD volume disagreement: {path.name}: {ve}")
        require(be<.04,f"Mesh/CAD bounds disagreement: {path.name}: {be}")
        result["cad_agreement"]={"volume_relative_error":float(ve),"maximum_bounds_error_mm":be}
    return result

def validate_exports(directory,check_step=True):
    directory=Path(directory);manifest=json.loads((directory/"exports.json").read_text())
    root=Path(__file__).resolve().parents[1]
    for name,expected in manifest["sources_sha256"].items():
        require((root/name).is_file(),f"Missing source: {name}")
        require(sha256(root/name)==expected,f"Source changed since export: {name}")
    rows=[]
    for part in manifest["parts"]:
        stl,step=directory/part["stl"],directory/part["step"]
        require(sha256(stl)==part["stl_sha256"],f"Changed STL: {stl.name}")
        require(sha256(step)==part["step_sha256"],f"Changed STEP: {step.name}")
        row={"name":part["name"],"mesh":validate_mesh(stl,part["cad"])}
        if check_step:
            imported=cq.importers.importStep(str(step)).val()
            sm=solid_metrics(imported)
            require(abs(sm["volume_mm3"]-part["cad"]["volume_mm3"])<
                    max(.001,part["cad"]["volume_mm3"]*1e-7),f"STEP volume changed: {part['name']}")
            row["step_roundtrip"]=sm
        rows.append(row)
    result={"schema":1,"family":manifest["family"],"variant":manifest["variant"],"status":"PASS",
        "scope":"Solid/mesh/export checks; family measurements, slicing and physical fit are separate",
        "sources_sha256":manifest["sources_sha256"],"exports_sha256":sha256(directory/"exports.json"),
        "versions":versions(),"parts":rows}
    write_json(directory/"validation.json",result)
    return result
