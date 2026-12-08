"""Adversarial checks that export qualification rejects damaged mesh artifacts."""
import sys
from pathlib import Path
import tempfile
import unittest
import cadquery as cq
import numpy as np
import trimesh

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from fablib import export_parts,validate_exports,validate_mesh


class ExportQualification(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.shape=cq.Workplane("XY").box(30,24,6,centered=(True,True,False)).faces(">Z").workplane().hole(7)
        export_parts(self.root,[{"name":"witness","shape":self.shape}],family="test",variant="witness")
    def tearDown(self): self.temp.cleanup()
    def test_exact_solid_roundtrip_and_mesh_pass(self):
        result=validate_exports(self.root)
        self.assertEqual(result["parts"][0]["mesh"]["connected_components"],1)
        self.assertEqual(result["parts"][0]["mesh"]["self_intersecting_triangles_meshlab"],0)
    def test_missing_face_is_rejected(self):
        m=trimesh.load_mesh(self.root/"witness.stl");m.update_faces(np.arange(len(m.faces)-1))
        p=self.root/"open.stl";m.export(p)
        with self.assertRaisesRegex(ValueError,"watertight"): validate_mesh(p)
    def test_duplicate_face_is_rejected(self):
        m=trimesh.load_mesh(self.root/"witness.stl")
        broken=trimesh.Trimesh(vertices=m.vertices,faces=np.vstack([m.faces,m.faces[0]]),process=False)
        p=self.root/"duplicate.stl";broken.export(p)
        with self.assertRaisesRegex(ValueError,"duplicate"): validate_mesh(p)
    def test_floating_part_is_rejected(self):
        m=trimesh.load_mesh(self.root/"witness.stl");m.apply_translation([0,0,1]);p=self.root/"floating.stl";m.export(p)
        with self.assertRaisesRegex(ValueError,"bed"): validate_mesh(p)
    def test_stale_export_receipt_is_rejected(self):
        p=self.root/"witness.stl";raw=bytearray(p.read_bytes());raw[0]^=1;p.write_bytes(raw)
        with self.assertRaisesRegex(ValueError,"Changed STL"): validate_exports(self.root)
    def test_disconnected_parts_are_rejected(self):
        a=trimesh.creation.box([10,10,5]);a.apply_translation([0,0,2.5]);b=a.copy();b.apply_translation([20,0,0])
        p=self.root/"disconnected.stl";trimesh.util.concatenate([a,b]).export(p)
        with self.assertRaisesRegex(ValueError,"Disconnected"): validate_mesh(p)


if __name__=="__main__": unittest.main()
