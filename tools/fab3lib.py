"""Collection III directional contact witnesses; no physical load certification."""
from __future__ import annotations
import math
import numpy as np
from fablib import as_shape, require
from fab2lib import exact_distance, pose_shape, pose_points, bearing_witness, insertion_witness


def opposed_planar_contact_area(a, b, tolerance_mm=1e-6):
    """Intersect finite opposed planar faces, including inclined bearing faces."""
    patches=[]
    for fa in as_shape(a).Faces():
        if fa.geomType()!='PLANE': continue
        na=np.asarray(fa.normalAt().toTuple(),dtype=float)
        ca=np.asarray(fa.Center().toTuple(),dtype=float)
        for fb in as_shape(b).Faces():
            if fb.geomType()!='PLANE': continue
            nb=np.asarray(fb.normalAt().toTuple(),dtype=float)
            cb=np.asarray(fb.Center().toTuple(),dtype=float)
            if np.dot(na,nb)>-1+1e-7: continue
            if abs(np.dot(cb-ca,na))>tolerance_mm: continue
            shared=fa.intersect(fb)
            area=sum(float(face.Area()) for face in shared.Faces())
            if area>1e-8:
                patches.append({'area_mm2':area,'normal_from_fixed':na.tolist(),
                                'fixed_face_centre_mm':ca.tolist()})
    return float(sum(p['area_mm2'] for p in patches)),patches


def directional_stop_witness(fixed, moving, press_direction, *,
                             release_direction=None, press_mm=.05, release_mm=.2,
                             contact_kind='planar', minimum_contact_area_mm2=None):
    """Verify a configured contact and a stop in a declared loading direction.

    A tangent witness intentionally makes no positive-area assertion. Its family
    verifier must separately identify every required contact face or line; a
    single zero shape distance does not prove two-sided V support or stability.
    Release is an independent displaced negative, not a continuous path proof.
    """
    require(contact_kind in ('planar','tangent'),'Unknown contact kind')
    require(press_mm>0 and release_mm>0,'Contact probes must move')
    def unit(vector):
        v=np.asarray(vector,dtype=float)
        require(v.shape==(3,) and np.isfinite(v).all() and np.linalg.norm(v)>0,
                'Invalid contact direction')
        return v/np.linalg.norm(v)
    pressure=unit(press_direction)
    release=unit(-pressure if release_direction is None else release_direction)
    fixed,moving=as_shape(fixed),as_shape(moving)
    gap=exact_distance(fixed,moving)
    overlap=float(fixed.intersect(moving).Volume())
    require(gap<1e-6,'Configured contact has a gap')
    require(overlap<1e-6,'Configured contact penetrates its support')
    area,patches=opposed_planar_contact_area(fixed,moving)
    if contact_kind=='planar':
        require(minimum_contact_area_mm2 is not None and minimum_contact_area_mm2>0,
                'Planar bearing needs a positive area target')
        require(area>=minimum_contact_area_mm2-1e-6,'Insufficient inclined planar bearing area')
    else:
        require(minimum_contact_area_mm2 is None,'Tangent witness cannot claim planar bearing area')
    pressed=moving.translate(tuple(pressure*press_mm))
    stop_volume=float(fixed.intersect(pressed).Volume())
    require(stop_volume>1e-6,'No solid stop in declared press direction')
    released=moving.translate(tuple(release*release_mm))
    released_gap=exact_distance(fixed,released)
    released_overlap=float(fixed.intersect(released).Volume())
    require(released_gap>1e-6 and released_overlap<1e-6,
            'Released negative retains contact or penetration')
    return {'status':'PASS','contact_kind':contact_kind,'gap_mm':gap,
            'seated_intersection_mm3':overlap,'planar_contact_area_mm2':area,
            'planar_contact_patches':patches,
            'press_direction':pressure.tolist(),'press_mm':press_mm,
            'press_intersection_mm3':stop_volume,'release_direction':release.tolist(),
            'release_mm':release_mm,'released_gap_mm':released_gap,
            'released_negative_rejected':True,
            'scope':'Exact configured geometric contact and finite directional probes. Tangent contact is not positive-area bearing. No friction, calibration, strength or physical-fit claim.'}
