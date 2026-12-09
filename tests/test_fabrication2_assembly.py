"""Adversarial tests of the new pose/contact authority, not model snapshots."""
import sys
from pathlib import Path
import unittest
import cadquery as cq
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from fab2lib import pose_shape,pose_points,bearing_witness

class AssemblyAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.fixed=cq.Workplane("XY").box(20,20,4,centered=(True,True,False)).val()
        self.moving=cq.Workplane("XY").box(10,8,3,centered=(True,True,False)).translate((0,0,4)).val()
    def test_exact_seating_and_lifted_negative(self):
        r=bearing_witness(self.fixed,self.moving,79.9,80)
        self.assertAlmostEqual(r["contact_area_mm2"],80,places=6)
        self.assertTrue(r["lifted_negative_rejected"])
    def test_floating_pose_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"gap"):
            bearing_witness(self.fixed,self.moving.translate((0,0,.15)),79.9,80)
    def test_penetration_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"penetrates"):
            bearing_witness(self.fixed,self.moving.translate((0,0,-.1)),79.9,80)
    def test_small_contact_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"bearing contact"):
            bearing_witness(self.fixed,self.moving.translate((13,0,0)),79.9,80)
    def test_pose_rotation_order_matches_solid_vertices(self):
        source=cq.Workplane("XY").box(3,5,7,centered=(False,False,False)).val()
        pose={"rotate_xyz_deg":[90,0,35],"translate_mm":[13,-5,9]}
        points=np.array([v.toTuple() for v in source.Vertices()])
        expected=pose_points(points,pose)
        actual=np.array([v.toTuple() for v in pose_shape(source,pose).Vertices()])
        self.assertTrue(all(np.linalg.norm(actual-p,axis=1).min()<1e-7 for p in expected))
if __name__=="__main__": unittest.main()
