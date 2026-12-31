"""Measure geometric stability proxies, not the unknown physical mouse mass distribution."""
import argparse,json,struct
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
ap=argparse.ArgumentParser();ap.add_argument('input',type=Path);ap.add_argument('--prior',type=Path);args=ap.parse_args()
p=Path(__file__).parent
def read(f):
 b=f.read_bytes();return np.frombuffer(b,offset=84,count=struct.unpack_from('<I',b,80)[0],dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')])['v'].astype(float)
summary_path=p/'G602-Cradle-R03-actual.json';summary=json.loads(summary_path.read_text())
aux=np.load(p/'preview-shape.npz');c=np.cos(np.deg2rad(float(aux['lean'])));s=np.sin(np.deg2rad(float(aux['lean'])))
m=read(args.input);lo=m.reshape(-1,3).min(0);hi=m.reshape(-1,3).max(0)
a=np.linalg.norm(np.cross(m[:,1]-m[:,0],m[:,2]-m[:,0]),axis=1)
cent=(m.mean(1)*a[:,None]).sum(0)/a.sum()
q=hi[1]-cent[1];t=cent[2]-(lo[2]+hi[2])/2;x=cent[0]-(lo[0]+hi[0])/2
src=np.array([x,s*q+c*t,c*q-s*t+float(aux['offset'])])
def measure(f):
 d=read(f);pts=d.reshape(-1,3)
 H=ConvexHull(pts[pts[:,2]<.05,:2]);n=H.equations[:,:2];off=H.equations[:,2]
 vol=np.einsum('ij,ij->i',d[:,0],np.cross(d[:,1],d[:,2]))/6
 centroid=(vol[:,None]*d.sum(1)/4).sum(0)/vol.sum()
 return dict(base_contact_hull_area_mm2=float(H.volume),source_surface_centroid_projection_mm=src.tolist(),source_centroid_edge_margin_mm=float((-n@src[:2]-off).min()),stand_volume_centroid_mm=centroid.tolist(),stand_centroid_edge_margin_mm=float((-n@centroid[:2]-off).min()))
S=measure(p/'Logitech-G602-Cradle-R03-actual.stl')
assert S['source_centroid_edge_margin_mm']>30 and S['stand_centroid_edge_margin_mm']>30
summary['geometric_stability_proxy']=S
if args.prior: summary['R02_geometric_stability_proxy']=measure(args.prior)
summary_path.write_text(json.dumps(summary,indent=2))
print(S)
