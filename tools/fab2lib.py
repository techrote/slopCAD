"""Collection002 rigid-pose and exact horizontal-bearing helpers.

These supplement unchanged fablib.py. Assembly contact is a geometric witness;
it is not a load rating or proof of printed fit.
"""
from __future__ import annotations
import math
import cadquery as cq
import numpy as np
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from fablib import as_shape, require

def pose_matrix(pose):
    """Column-vector rotation Rz @ Ry @ Rx, followed by translation."""
    angles=pose.get("rotate_xyz_deg",[0,0,0])
    translation=pose.get("translate_mm",[0,0,0])
    require(len(angles)==len(translation)==3,"Pose needs three angles and translations")
    require(all(math.isfinite(float(x)) for x in [*angles,*translation]),"Nonfinite pose")
    a,b,c=np.radians(angles)
    rx=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
    ry=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]])
    rz=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])
    m=np.eye(4);m[:3,:3]=rz@ry@rx;m[:3,3]=translation
    return m

def pose_shape(shape,pose):
    shape=as_shape(shape)
    for axis,angle in zip(((1,0,0),(0,1,0),(0,0,1)),pose.get("rotate_xyz_deg",[0,0,0])):
        if abs(angle)>1e-12: shape=shape.rotate((0,0,0),axis,float(angle))
    return shape.translate(tuple(pose.get("translate_mm",[0,0,0])))

def pose_points(points,pose):
    m=pose_matrix(pose)
    return np.asarray(points)@m[:3,:3].T+m[:3,3]

def exact_distance(a,b):
    query=BRepExtrema_DistShapeShape(as_shape(a).wrapped,as_shape(b).wrapped)
    query.Perform()
    require(query.IsDone(),"Exact distance query did not finish")
    return float(query.Value())

def horizontal_faces(shape,sign):
    rows=[]
    for face in as_shape(shape).Faces():
        if face.geomType()=="PLANE" and abs(face.normalAt().z-sign)<1e-7:
            rows.append((float(face.Center().z),face))
    return rows

def horizontal_contact_area(fixed,moving,tolerance_mm=1e-6):
    """Sum actual coplanar, oppositely facing horizontal surface intersections."""
    rows=[]
    for za,fa in horizontal_faces(fixed,1):
        for zb,fb in horizontal_faces(moving,-1):
            if abs(za-zb)<=tolerance_mm:
                shared=fa.intersect(fb)
                area=sum(float(f.Area()) for f in shared.Faces())
                if area>1e-8: rows.append({"z_mm":(za+zb)/2,"area_mm2":area})
    return float(sum(r["area_mm2"] for r in rows)),rows

def bearing_witness(fixed,moving,minimum_contact_area_mm2,
                    expected_contact_area_mm2=None,downward_probe_mm=.05,lift_mm=.2):
    """Require zero gap, bearing area, no penetration, a stop and a lifted negative.

    expected_contact_area_mm2 refers to declared bearing patches. It need not be
    the entire underside of a bridging component such as an axle.
    """
    fixed,moving=as_shape(fixed),as_shape(moving)
    require(minimum_contact_area_mm2>0,"A positive contact target is required")
    require(downward_probe_mm>0 and lift_mm>0,"Contact probes must move")
    gap=exact_distance(fixed,moving)
    overlap=float(fixed.intersect(moving).Volume())
    area,patches=horizontal_contact_area(fixed,moving)
    require(gap<1e-6,"Assembly has a gap above its gravity stop")
    require(overlap<1e-6,"Seated assembly penetrates receiver")
    require(area>=minimum_contact_area_mm2-1e-6,"Insufficient horizontal bearing contact")
    fraction=None
    if expected_contact_area_mm2 is not None:
        require(expected_contact_area_mm2>0,"Invalid expected bearing area")
        fraction=area/expected_contact_area_mm2
        require(fraction>=.999,"Declared bearing patch is not fully seated")
    downward=float(fixed.intersect(moving.translate((0,0,-downward_probe_mm))).Volume())
    require(downward>1e-6,"No downward stop below seated component")
    lifted=moving.translate((0,0,lift_mm))
    lifted_area,_=horizontal_contact_area(fixed,lifted)
    require(lifted_area<1e-6,"Lifted negative retains horizontal bearing contact")
    return {"status":"PASS","gap_mm":gap,"seated_intersection_mm3":overlap,
            "contact_area_mm2":area,"contact_patches":patches,
            "expected_contact_fraction":fraction,"downward_probe_mm":downward_probe_mm,
            "downward_intersection_mm3":downward,"negative_lift_mm":lift_mm,
            "lifted_horizontal_contact_area_mm2":lifted_area,
            "lifted_negative_rejected":True,
            "scope":"Exact solid geometry; material, friction, hardware and printed loads untested"}

def insertion_witness(fixed,moving,axis=(0,0,1),distances=(0,1,5,15,30)):
    """Finite sampled rigid withdrawal; no continuous-path or tool-head proof."""
    rows=[]
    v=np.asarray(axis,dtype=float);require(np.linalg.norm(v)>0,"Zero insertion axis")
    v=v/np.linalg.norm(v)
    for distance in distances:
        moved=as_shape(moving).translate(tuple(v*float(distance)))
        overlap=float(as_shape(fixed).intersect(moved).Volume())
        require(overlap<1e-6,f"Withdrawal interference at {distance} mm")
        rows.append({"travel_mm":float(distance),"intersection_mm3":overlap})
    return {"status":"PASS","axis":v.tolist(),"samples":rows,
            "scope":"Named finite sample positions, not a continuous swept-volume proof"}
