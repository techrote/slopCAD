"""Adversarial geometry witnesses for inclined and tangent contact authority."""
import math,sys,unittest
from pathlib import Path
import cadquery as cq
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from fab3lib import directional_stop_witness

class DirectionalContactTests(unittest.TestCase):
    def tilted(self):
        fixed=cq.Workplane('XY').box(20,12,4,centered=(True,True,False)).val()
        moving=cq.Workplane('XY').box(20,12,3,centered=(True,True,False)).translate((0,0,4)).val()
        return tuple(s.rotate((0,0,0),(1,0,0),30) for s in (fixed,moving))
    def test_inclined_contact(self):
        fixed,moving=self.tilted()
        r=directional_stop_witness(fixed,moving,(0,.5,-math.sqrt(3)/2),minimum_contact_area_mm2=239.9)
        self.assertAlmostEqual(r['planar_contact_area_mm2'],240,places=5)
    def test_floating_inclined_part(self):
        fixed,moving=self.tilted()
        with self.assertRaisesRegex(ValueError,'gap'):
            directional_stop_witness(fixed,moving.translate((0,-.05,math.sqrt(3)*.05)),(0,.5,-math.sqrt(3)/2),minimum_contact_area_mm2=239.9)
    def test_penetrating_inclined_part(self):
        fixed,moving=self.tilted()
        with self.assertRaisesRegex(ValueError,'penetrates'):
            directional_stop_witness(fixed,moving.translate((0,.05,-math.sqrt(3)*.05)),(0,.5,-math.sqrt(3)/2),minimum_contact_area_mm2=239.9)
    def tangent_pair(self):
        v=cq.Workplane('XZ').polyline([(-20,0),(20,0),(20,24),(0,4),(-20,24)]).close().extrude(20).translate((0,10,0)).val()
        rod=cq.Solid.makeCylinder(5,12,cq.Vector(0,-6,4+5*math.sqrt(2)),cq.Vector(0,1,0))
        return v,rod
    def test_cylinder_tangency_is_not_area(self):
        fixed,moving=self.tangent_pair()
        r=directional_stop_witness(fixed,moving,(0,0,-1),contact_kind='tangent')
        self.assertAlmostEqual(r['planar_contact_area_mm2'],0,places=7)
        self.assertGreater(r['press_intersection_mm3'],0)
    def test_tangency_cannot_satisfy_area_target(self):
        fixed,moving=self.tangent_pair()
        with self.assertRaisesRegex(ValueError,'bearing area'):
            directional_stop_witness(fixed,moving,(0,0,-1),minimum_contact_area_mm2=1)
    def test_vertical_touch_does_not_prove_downward_stop(self):
        fixed=cq.Workplane('XY').box(10,10,10).val()
        moving=cq.Workplane('XY').box(4,8,6).translate((7,0,0)).val()
        with self.assertRaisesRegex(ValueError,'No solid stop'):
            directional_stop_witness(fixed,moving,(0,0,-1),minimum_contact_area_mm2=47)
if __name__=='__main__':unittest.main()
